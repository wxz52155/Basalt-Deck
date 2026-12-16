# -*- coding: utf-8 -*-
"""Basalt Deck core: engine discovery, config generation, preflight, process control and live telemetry.

Only the Python standard library is used so the app runs on a stock Python 3.11+ install.
"""
from __future__ import annotations

import concurrent.futures
import ctypes
import glob
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from pathlib import Path

APP_NAME = "Basalt Deck"
APP_ID = "basalt-deck"
APP_VERSION = "2.1.3"
REPO_APP = "wxz52155/Basalt-Deck"
REPO_ENGINE = "jesdga95/basalt"
GITHUB_API = "https://api.github.com"
# GitHub 有时直连不通：按顺序尝试直连和几个公开镜像（前缀 + 原始 GitHub 地址）。
UPDATE_MIRRORS = [
    {"id": "direct", "name": "GitHub 直连", "prefix": ""},
    {"id": "gh-proxy", "name": "gh-proxy.com 镜像", "prefix": "https://gh-proxy.com/"},
    {"id": "ghfast", "name": "ghfast.top 镜像", "prefix": "https://ghfast.top/"},
    {"id": "moeyy", "name": "moeyy.xyz 镜像", "prefix": "https://github.moeyy.xyz/"},
    {"id": "gitmirror", "name": "gitmirror 镜像", "prefix": "https://hub.gitmirror.com/"},
]
VRAM_RESERVE_MIN_MIB = 1024
RAM_RESERVE_DEFAULT_MIB = 2048
IS_WIN = os.name == "nt"
CREATE_NO_WINDOW = 0x08000000 if IS_WIN else 0
CREATE_NEW_PROCESS_GROUP = 0x00000200 if IS_WIN else 0
BASALT_HEADER = struct.Struct("<8sIIQBB6s32s")
BASALT_ENTRY = struct.Struct("<64sQQ32sB15s")
BASALT_MAGIC = b"BASALTMF"

# 按架构的模型能力表（来自 Basalt 0.8 的 data/flags.toml 与 docs/models）：
#   - 只有带 n-gram 表的架构接受 --ple-io（其它模型传了会报 unknown argument: --ple-io）
#   - 只有 qwen4exp 接受 --drafter NAME；--spec 见 SPEC_ARCHS
#   - 每个架构接受的 --kv 值不同（第一个为默认）；模型自己会拒绝别的值
PLE_ARCHS = ("qwen4exp", "deepseek41", "hy4flash")
DRAFTER_ARCHS = ("qwen4exp",)
SPEC_ARCHS = ("qwen4exp", "deepseek41", "qwen35", "qwen35moe", "hy4flash", "inkling2", "ernie55", "gemma4", "glm5next")
KV_BY_ARCH = {
    "qwen4exp": (["fp16", "int8", "nvfp4", "k8v4", "k8v5"], "nvfp4"),
    "qwen35": (["fp16", "int8", "nvfp4", "k8v5"], "int8"),
    "qwen35moe": (["fp16", "int8", "nvfp4", "k8v4", "k8v5"], "int8"),
    "deepseek41": (["fp8", "fp16"], "fp8"),
    "hy4flash": (["fp16", "fp8", "f32"], "fp16"),
    "inkling2": (["fp16", "fp8", "int8", "nvfp4"], "int8"),
    "ernie55": (["fp8", "fp16"], "fp8"),
    "gemma4": (["fp16", "fp8"], "fp16"),
}
_MODEL_CAPS_CACHE = {}


def read_model_caps(path):
    """从 .basalt 文件头 + meta 段读取模型的真实能力（不需要启动引擎）：

        arch      架构名（gemma4 / qwen4exp / deepseek41 / ...）
        vision    模型包里是否有视觉投影器（meta.vision 且带 vision/ 段）
        ple       是否有 n-gram 表（支持 --ple-io）
        drafter   是否支持 --drafter
        spec      是否支持 --spec
        kv / kv_default   该架构接受的 --kv 取值

    结果按 (路径, mtime, 大小) 缓存；文件不存在或读不了返回 None。
    """
    try:
        p = Path(path)
        st = p.stat()
    except Exception:
        return None
    key = (os.path.normcase(str(p)), st.st_mtime_ns, st.st_size)
    if key in _MODEL_CAPS_CACHE:
        return _MODEL_CAPS_CACHE[key]
    caps = None
    try:
        with open(p, "rb") as fh:
            head = fh.read(64 << 10)
            if len(head) >= BASALT_HEADER.size:
                magic, version, n_sections, _fb, _part, _extra, _z, _pack = BASALT_HEADER.unpack_from(head, 0)
                max_sections = ((64 << 10) - BASALT_HEADER.size) // BASALT_ENTRY.size
                if magic == BASALT_MAGIC and version in (2, 3) and 0 < n_sections <= max_sections:
                    sections = {}
                    for i in range(n_sections):
                        raw_name, off, size, _sha, _pt, _z2 = BASALT_ENTRY.unpack_from(
                            head, BASALT_HEADER.size + i * BASALT_ENTRY.size)
                        sections[raw_name.split(b"\0", 1)[0].decode("utf-8", "replace")] = (off, size)
                    meta = {}
                    if "meta" in sections:
                        off, size = sections["meta"]
                        # meta 段带 tensors 列表，实测 11~12 MB；给 32 MB 上限足够且不至于读爆内存
                        if 0 < size <= (32 << 20):
                            fh.seek(off)
                            try:
                                meta = json.loads(fh.read(size).decode("utf-8", "replace"))
                            except Exception:
                                meta = {}
                    gguf_kv = meta.get("gguf_kv") if isinstance(meta.get("gguf_kv"), dict) else {}
                    arch = str(meta.get("arch") or gguf_kv.get("general.architecture") or "").strip().lower()
                    has_vis_section = "vision/mmproj" in sections or any(n.startswith("vision/") for n in sections)
                    vision = bool(meta.get("vision")) or has_vis_section
                    ple = arch in PLE_ARCHS or any(".ple." in str(k).lower() for k in gguf_kv.keys())
                    kv_entry = KV_BY_ARCH.get(arch)
                    caps = {
                        "arch": arch or "unknown",
                        "known": bool(arch),
                        "vision": bool(vision),
                        "ple": bool(ple),
                        "drafter": arch in DRAFTER_ARCHS,
                        "spec": (arch in SPEC_ARCHS) if arch else True,
                        "kv": list(kv_entry[0]) if kv_entry else None,
                        "kv_default": kv_entry[1] if kv_entry else None,
                        "sections": sorted(sections.keys()),
                    }
    except Exception:
        caps = None
    _MODEL_CAPS_CACHE[key] = caps
    return caps

PRESETS = [
    {
        "id": "daily",
        "name": "日常轻快",
        "badge": "32K",
        "context": 32768,
        "desc": "短对话、代码补全、快速问答，占用最低。",
    },
    {
        "id": "long",
        "name": "长文工作",
        "badge": "128K",
        "context": 131072,
        "desc": "项目级问答、长文档总结，日常主力档。",
    },
    {
        "id": "ultra",
        "name": "超长上下文",
        "badge": "256K",
        "context": 262144,
        "desc": "整本资料、长对话不断片，16G 卡的甜点档。",
    },
    {
        "id": "extreme",
        "name": "极限 1M",
        "badge": "1M",
        "context": 1048576,
        "desc": "超长任务备用，启动前务必先做内存预检。",
    },
]

# Verified 2026-12-16: file sizes are the real Hugging Face blob sizes, the 16 GB-card notes come
# from Basalt 0.8's own docs/models pages. "level": fits (runs on 16 GB + 48 GB), tight (runs, but
# little headroom), no (does not fit a 16 GB card / 48 GB RAM).
RECOMMENDED_MODELS = [
    {
        "name": "Qwen4-35B-A3B · NVFP4",
        "level": "fits",
        "tag": "本机已装",
        "size": "32.0 GiB",
        "spec": "MoE 35B（激活 3B）· 1M 上下文 · 视觉 / 视频 · DFlash 2 + MTP 草稿",
        "fit": "16G + 48G 可跑：放不下的专家驻留内存。本机实测 14.8 GB 显存 + 约 22 GB 内存，256K 上下文，约 128–152 tok/s。",
        "note": "官方默认推荐包，你现在用的就是它（Swift 版为同体积微调）。",
        "repo": "jesdga/Qwen4-35B-A3B-Basalt",
        "file": "Qwen4-35B-A3B-NVFP4.basalt",
    },
    {
        "name": "Qwen4-35B-A3B · STQ 3.0bpw（16GB 版）",
        "level": "fits",
        "tag": "社区 16G 调优",
        "size": "26.6 GiB",
        "spec": "MoE 35B · 1M 上下文 · 视觉 / 视频 · DFlash 2 + MTP 草稿",
        "fit": "专为 16 GB 显存调优的社区量化包：官方文档给出 11.4 GiB 专家进显存，启动参数 --kv nvfp4 --max-context 262144，内存约 11.5–13.6 GiB，比 NVFP4 原版更省内存、显存里专家更多。",
        "note": "florian862-art 的 STQ-Trellis 社区包；同系列还有 12GB / 8GB 版。画质与速度官方未做基准，建议先用预检对比。",
        "repo": "florian862-art/Qwen4-35B-A3B-STQ-Basalt",
        "file": "Qwen4-35B-A3B-STQ-3.000bpw-16GB.basalt",
    },
    {
        "name": "Gemma 4 · 26B A4B NVFP4-F8",
        "level": "fits",
        "tag": "换口味",
        "size": "17.2 GiB",
        "spec": "MoE 26B（激活 4B）· 262K 上下文 · 视觉 · assistant 草稿",
        "fit": "官方文档实测 16 GB 卡可跑：262,144 上下文时每层 128 个专家有 71 个在显存、其余驻留内存；去掉视觉 16.0 GiB。",
        "note": "Google Gemma 4 系列，风格与 Qwen 差异大，适合对比着玩。",
        "repo": "jesdga/Gemma-4-Basalt",
        "file": "Gemma-4-26B-A4B-it-NVFP4-F8.basalt",
    },
    {
        "name": "Gemma 4 · 12B F8",
        "level": "fits",
        "tag": "最小最快",
        "size": "13.4 GiB",
        "spec": "稠密 12B · 262K 上下文 · 纯文本 · assistant 草稿",
        "fit": "权重 11.5 GiB 全进 16 GB 显存；官方文档：16 GB 卡 fp16 KV 约 7.4 万上下文，--kv fp8 约 19 万上下文。",
        "note": "这批里唯一能全量装进 16G 显存还有余量的包，启动快、响应快，但没有视觉。",
        "repo": "jesdga/Gemma-4-Basalt",
        "file": "Gemma-4-12B-it-F8.basalt",
    },
    {
        "name": "Inkling 2 Mini · NVFP4-MX8",
        "level": "tight",
        "tag": "1M 上下文",
        "size": "18.3 GiB",
        "spec": "MoE · 1M 上下文 · 视觉 · DSpark 草稿",
        "fit": "官方文档：单卡权重约 16.3 GiB（稠密 1.1 + 专家 14.7 + 草稿 0.48），16 GB 卡略超；上下文需要空间时会自动把最少路由的专家放进内存。",
        "note": "Thinking Machines Lab 的模型；16G 卡属于刚好卡线，建议先预检再决定。",
        "repo": "jesdga/Inkling-2-Mini-Basalt",
        "file": "Inkling-2-Mini-NVFP4-MX8.basalt",
    },
    {
        "name": "Qwen3.6-35B-A3B · NVFP4",
        "level": "no",
        "tag": "需 24G+ 显存",
        "size": "21.1 GiB",
        "spec": "MoE 35B（激活 3B）· 262K 上下文 · 视觉 / 视频 · MTP 草稿",
        "fit": "官方文档：全部权重和专家常驻主显卡（21.1 GiB），16 GB 单卡放不下，也不支持把专家放内存或多卡。",
        "note": "16G 卡别下；24 GB 及以上 Blackwell 单卡可以。",
        "repo": "jesdga/Qwen3.6-35B-A3B-Basalt",
        "file": "Qwen3.6-35B-A3B-NVFP4.basalt",
    },
    {
        "name": "Qwen3.8-27B · QUASAR NVFP4",
        "level": "no",
        "tag": "需 24G+ 显存",
        "size": "19.7 GiB",
        "spec": "稠密 27B · 262K 上下文 · 视觉 / 视频 · DFlash 2 草稿",
        "fit": "官方文档：显卡上要占约 16.0 GiB（带草稿器，关掉草稿器 14.0 GiB），另有 2.4 GiB 词嵌入在内存；16 GB 卡装不下模型本体，建议 24–32 GB 卡。",
        "note": "下载体积只有 19.7 GiB，但它是稠密模型，不能像 MoE 那样把专家放内存——别看体积小就下单。",
        "repo": "jesdga/Qwen3.8-27B-Basalt",
        "file": "Qwen3.8-27B-QUASAR-NVFP4.basalt",
    },
    {
        "name": "Qwen3.8-Flash-Next · NVFP4-DQ6_K",
        "level": "no",
        "tag": "旗舰 · 超大",
        "size": "122.6 GiB",
        "spec": "MoE 48 层 · 262K 上下文 · 视觉 / 视频 · MTP 草稿",
        "fit": "默认包 122.6 GiB；同仓库最小的 UD-IQ1_S 也要 65.6 GiB（其余包 67–179 GiB）。专家要放内存或多卡，16 GB 显存 + 48 GB 内存远远不够。",
        "note": "之前推荐里把它写成「约 20 GiB」是错的，特此更正：它属于旗舰大模型，不在 16G 单卡的射程内。",
        "repo": "jesdga/Qwen3.8-Flash-Next-Basalt",
        "file": "Qwen3.8-FN-NVFP4-DQ6_K.basalt",
    },
    {
        "name": "DeepSeek-V4.1-Flash · UD-IQ1_M",
        "level": "no",
        "tag": "巨无霸",
        "size": "242.1 GiB",
        "spec": "MoE 40 层 · 1M 上下文 · 视觉 · DSpark 草稿",
        "fit": "最小包 242 GiB（UD-IQ2_XXS 265.9 GiB，NVFP4 399 GiB），需要 256 GB 以上内存或大量 SSD 换页，16G + 48G 完全不适合。",
        "note": "列在这里只是让你知道生态里还有这么大的家伙，不用考虑下载。",
        "repo": "jesdga/DeepSeek-V4.1-Flash-1017-Basalt",
        "file": "DeepSeek-V4.1-Flash-1017-UD-IQ1_M.basalt",
    },
]


# ----------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------
def now_ts() -> float:
    return time.time()


def iso_now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def run_cmd(cmd, timeout=20, cwd=None, env=None):
    """Run a command without a shell and return (code, stdout, stderr)."""
    try:
        p = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        out = p.stdout.decode("utf-8", errors="replace")
        err = p.stderr.decode("utf-8", errors="replace")
        return p.returncode, out, err
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = (e.stderr or b"").decode("utf-8", errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        return 124, out, err + "\n[timeout]"
    except FileNotFoundError:
        return 127, "", "executable not found"
    except Exception as e:  # pragma: no cover - defensive
        return 1, "", str(e)


def parse_version(text: str):
    m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", text or "")
    if not m:
        return (0, 0, 0)
    return tuple(int(x) for x in m.groups())


def version_str(v) -> str:
    return ".".join(str(x) for x in v) if v else "0.0.0"


def strip_ansi(s: str) -> str:
    return re.sub(r"\x1b\[[0-9;?]*[ -/]*[@-~]", "", s or "")


def human_bytes(n) -> str:
    try:
        n = float(n)
    except Exception:
        return "-"
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(n) < 1024 or unit == "TiB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024.0
    return "-"


def loads_jsonc(text: str):
    """json.loads that tolerates // and /* */ comments outside strings."""
    out = []
    i, n = 0, len(text)
    in_str = False
    esc = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] not in "\r\n":
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue
        out.append(c)
        i += 1
    return json.loads("".join(out))


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def read_text_tail(path: Path, limit=12000) -> str:
    try:
        data = path.read_bytes()
        return data[-limit:].decode("utf-8", errors="replace")
    except Exception:
        return ""


def model_profile(name: str) -> dict:
    n = (name or "").lower()
    if "qwen4" in n or "flash-next" in n or "flash_next" in n or "flashnext" in n:
        return {"family": "Qwen4", "label": "Qwen4 系列", "kv": ["nvfp4", "int8", "fp16", "k8v4", "k8v5"],
                "kv_default": "nvfp4", "ple": True, "drafter": True, "context_max": 1048576,
                "vision": True, "alias_hint": "qwen4"}
    if "deepseek" in n:
        return {"family": "DeepSeek", "label": "DeepSeek-V4.1", "kv": ["fp8", "fp16"], "kv_default": "fp8",
                "ple": True, "drafter": False, "context_max": 1048576, "vision": True, "alias_hint": "deepseek"}
    if "qwen3.8-27b" in n or "qwen38-27b" in n or "qwen3_8-27b" in n:
        return {"family": "Qwen3.8-27B", "label": "Qwen3.8-27B", "kv": ["int8", "nvfp4", "fp16", "k8v5"],
                "kv_default": "int8", "ple": False, "drafter": False, "context_max": 262144, "vision": True,
                "alias_hint": "qwen38"}
    if "qwen3.6" in n or "qwen36" in n:
        return {"family": "Qwen3.6", "label": "Qwen3.6-35B-A3B", "kv": ["int8", "nvfp4", "fp16", "k8v5"],
                "kv_default": "int8", "ple": False, "drafter": False, "context_max": 262144, "vision": True,
                "alias_hint": "qwen36"}
    if "hy4" in n:
        return {"family": "Hy4", "label": "Hy4-flash", "kv": ["fp16", "fp8", "f32"], "kv_default": "fp16",
                "ple": True, "drafter": False, "context_max": 1048576, "vision": True, "alias_hint": "hy4"}
    if "inkling" in n:
        return {"family": "Inkling", "label": "Inkling 2 Mini", "kv": ["int8", "nvfp4", "fp8", "fp16"],
                "kv_default": "int8", "ple": False, "drafter": False, "context_max": 1048576, "vision": True,
                "alias_hint": "inkling"}
    if "ernie" in n:
        return {"family": "ERNIE", "label": "ERNIE-5.5-Flash", "kv": ["fp8", "fp16"], "kv_default": "fp8",
                "ple": False, "drafter": False, "context_max": 1048576, "vision": False, "alias_hint": "ernie"}
    if "gemma" in n:
        return {"family": "Gemma", "label": "Gemma 4", "kv": ["fp16", "fp8"], "kv_default": "fp16",
                "ple": False, "drafter": False, "context_max": 262144, "vision": True, "alias_hint": "gemma"}
    if "glm" in n:
        return {"family": "GLM", "label": "GLM-5.3-Flash", "kv": ["fp16", "int8", "nvfp4"], "kv_default": "fp16",
                "ple": False, "drafter": False, "context_max": 262144, "vision": False, "alias_hint": "glm"}
    return {"family": "Basalt", "label": "Basalt 模型", "kv": ["fp16", "int8", "nvfp4"], "kv_default": "fp16",
            "ple": False, "drafter": False, "context_max": 1048576, "vision": True, "alias_hint": "model"}


def clean_alias(s: str) -> str:
    s = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff._-]+", "-", (s or "").strip()).strip("-._")
    return s[:64]


# ----------------------------------------------------------------------------
# Windows helpers: Job Object, RAM, process tree
# ----------------------------------------------------------------------------
class _WinJob:
    """Kill-on-close job object so the engine tree never outlives Basalt Deck."""

    def __init__(self):
        self.handle = None
        if not IS_WIN:
            return
        try:
            from ctypes import wintypes

            k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            k32.CreateJobObjectW.restype = wintypes.HANDLE
            k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
            k32.SetInformationJobObject.restype = wintypes.BOOL
            k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
            k32.AssignProcessToJobObject.restype = wintypes.BOOL
            k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
            k32.TerminateJobObject.restype = wintypes.BOOL
            k32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
            k32.CloseHandle.restype = wintypes.BOOL
            k32.CloseHandle.argtypes = [wintypes.HANDLE]

            class IO_COUNTERS(ctypes.Structure):
                _fields_ = [(n, ctypes.c_ulonglong) for n in (
                    "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                    "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

            class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
                _fields_ = [
                    ("PerProcessUserTimeLimit", ctypes.c_longlong),
                    ("PerJobUserTimeLimit", ctypes.c_longlong),
                    ("LimitFlags", wintypes.DWORD),
                    ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t),
                    ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t),
                    ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD),
                ]

            class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
                _fields_ = [
                    ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
                    ("IoInfo", IO_COUNTERS),
                    ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t),
                ]

            job = k32.CreateJobObjectW(None, None)
            if not job:
                return
            info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
            info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            ok = k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
            if not ok:
                k32.CloseHandle(job)
                return
            self._k32 = k32
            self.handle = job
        except Exception:
            self.handle = None

    def assign(self, proc) -> bool:
        if not self.handle or not IS_WIN:
            return False
        try:
            return bool(self._k32.AssignProcessToJobObject(self.handle, int(proc._handle)))
        except Exception:
            return False

    def terminate(self, code=1):
        if self.handle and IS_WIN:
            try:
                self._k32.TerminateJobObject(self.handle, code)
            except Exception:
                pass

    def close(self):
        if self.handle and IS_WIN:
            try:
                self._k32.CloseHandle(self.handle)
            except Exception:
                pass
            self.handle = None


def system_ram_mib() -> dict:
    if IS_WIN:
        try:
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            st = MEMORYSTATUSEX()
            st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
                total = st.ullTotalPhys / 1048576.0
                avail = st.ullAvailPhys / 1048576.0
                return {"total_mib": round(total), "available_mib": round(avail), "used_mib": round(total - avail)}
        except Exception:
            pass
    else:
        try:
            vals = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                k, v = line.split(":", 1)
                vals[k] = int(v.strip().split()[0]) / 1024.0
            total = vals.get("MemTotal", 0)
            avail = vals.get("MemAvailable", vals.get("MemFree", 0))
            return {"total_mib": round(total), "available_mib": round(avail), "used_mib": round(total - avail)}
        except Exception:
            pass
    return {"total_mib": 0, "available_mib": 0, "used_mib": 0}


def nvidia_smi_gpus() -> list:
    if not shutil.which("nvidia-smi") and not Path("C:/Windows/System32/nvidia-smi.exe").exists():
        return []
    code, out, _ = run_cmd(
        ["nvidia-smi",
         "--query-gpu=index,name,memory.total,memory.used,utilization.gpu,temperature.gpu,power.draw,power.limit",
         "--format=csv,noheader,nounits"],
        timeout=3,
    )
    if code != 0:
        return []
    gpus = []
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 8:
            continue
        try:
            gpus.append({
                "index": int(float(parts[0])),
                "name": parts[1],
                "mem_total_mib": round(float(parts[2])),
                "mem_used_mib": round(float(parts[3])),
                "util_pct": round(float(parts[4])),
                "temp_c": round(float(parts[5])),
                "power_w": round(float(parts[6]), 1),
                "power_limit_w": round(float(parts[7]), 1),
            })
        except Exception:
            continue
    return gpus


def _win_process_parent_map():
    """Return {pid: ppid} using Toolhelp32; empty dict when unavailable."""
    if not IS_WIN:
        return {}
    try:
        from ctypes import wintypes

        TH32CS_SNAPPROCESS = 0x2

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [
                ("dwSize", wintypes.DWORD),
                ("cntUsage", wintypes.DWORD),
                ("th32ProcessID", wintypes.DWORD),
                ("th32DefaultHeapID", ctypes.c_void_p),
                ("th32ModuleID", wintypes.DWORD),
                ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD),
                ("pcPriClassBase", ctypes.c_long),
                ("dwFlags", wintypes.DWORD),
                ("szExeFile", wintypes.WCHAR * 260),
            ]

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        k32.Process32FirstW.restype = wintypes.BOOL
        k32.Process32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
        k32.Process32NextW.restype = wintypes.BOOL
        k32.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
        k32.CloseHandle.restype = wintypes.BOOL
        k32.CloseHandle.argtypes = [wintypes.HANDLE]

        snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if not snap or snap == wintypes.HANDLE(-1).value:
            return {}
        pmap = {}
        entry = PROCESSENTRY32W()
        entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        ok = k32.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            pmap[int(entry.th32ProcessID)] = int(entry.th32ParentProcessID)
            ok = k32.Process32NextW(snap, ctypes.byref(entry))
        k32.CloseHandle(snap)
        return pmap
    except Exception:
        return {}


def descendant_pids(root_pid: int) -> set:
    pmap = _win_process_parent_map()
    if not pmap:
        return {root_pid}
    children = {}
    for pid, ppid in pmap.items():
        children.setdefault(ppid, []).append(pid)
    seen = {root_pid}
    stack = [root_pid]
    while stack:
        cur = stack.pop()
        for ch in children.get(cur, []):
            if ch not in seen:
                seen.add(ch)
                stack.append(ch)
    return seen


# ----------------------------------------------------------------------------
# DeckCore
# ----------------------------------------------------------------------------
def friendly_plan_why(why: str, mem: dict | None = None) -> str:
    """Turn the planner's terse English verdict reason into a plain-Chinese explanation."""
    w = (why or "").strip()
    if not w:
        return "内存预检判定当前配置放不下"
    m = re.search(r"--max-context\s+(\d+)\s*:?\s*its KV leaves the main card's expert cache\s+(\d+)\s+slots,\s*a token needs\s+(\d+)", w)
    if m:
        ctx, slots, need = int(m.group(1)), int(m.group(2)), int(m.group(3))
        tip = f"上下文 {ctx:,} 太大：KV 缓存把主显卡的可用显存占满了，留给专家缓存的位置只剩 {slots} 个（每个 token 的 KV 要占 {need:,} 字节）。"
        if mem and isinstance(mem.get("largest_context"), dict):
            cur = mem.get("kv") or ""
            row = mem["largest_context"].get(cur) or {}
            fit = int(row.get("starts") or 0)
            if 0 < fit < ctx:
                tip += f"当前 {cur} KV 下，能放下的最大上下文约为 {fit:,}。"
        return tip + "把上下文调小，或换用更省显存的 KV 类型（int8 / nvfp4 / k8v4）就能启动。"
    if re.search(r"lower --max-context", w) and re.search(r"slots?", w):
        return "并行会话的 KV 放不下：降低并发数（max-running）或上下文长度即可。" + f"（原文：{w}）"
    if re.search(r"lower --max-context|smaller --max-context", w):
        return "显存不够放下当前上下文：把上下文调小，或换用更省显存的 KV 类型。" + f"（原文：{w}）"
    if re.search(r"does not fit|do not fit|no room|not enough|too few|only \d+", w, re.I):
        return "当前参数在显卡上放不下：" + w
    return w


def plan_advice(plan: dict | None, entry: dict | None = None) -> list[str]:
    """Actionable suggestions derived from a --gpu-plan result."""
    out: list[str] = []
    if not isinstance(plan, dict):
        return out
    mem = plan.get("memory")
    if not isinstance(mem, dict):
        return out
    verdict = mem.get("verdict")
    entry = entry or {}
    kv = mem.get("kv") or entry.get("kv") or ""
    ctx = int(mem.get("context") or entry.get("max_context") or 0)
    if verdict == "no":
        lc = mem.get("largest_context") if isinstance(mem.get("largest_context"), dict) else {}
        row = lc.get(kv) or {}
        fits = int(row.get("fits") or 0)
        starts = int(row.get("starts") or 0)
        limit = fits or starts
        if limit and ctx and limit < ctx:
            out.append(f"把上下文从 {ctx:,} 降到 {limit:,} 左右（{kv} KV 下放得下的最大值）")
        best_kv, best_fit = "", 0
        for k, r in lc.items():
            f = int((r or {}).get("fits") or (r or {}).get("starts") or 0)
            if f > best_fit:
                best_kv, best_fit = k, f
        if best_kv and best_kv != kv and best_fit > limit:
            out.append(f"换用 {best_kv} KV：同样显存下最大能开到约 {best_fit:,} 上下文")
        mr = int(entry.get("max_running") or mem.get("running") or 1)
        if mr > 1:
            out.append(f"把并发数从 {mr} 降到 1：每个并发会话都要一份 KV 缓存")
        if entry.get("kv_pool") == "full":
            out.append("把 KV 池策略从「整段预占」改成「弹性增长」：按需分配，不再一上来就占满")
        out.append("关掉其他占用显卡的程序（浏览器硬件加速、游戏、其他推理服务）后重新预检")
    elif verdict == "ram":
        host = mem.get("host") or {}
        if host.get("experts"):
            out.append(f"有 {host.get('experts')} 个专家驻留内存，约 {round((host.get('expert_bytes') or 0) / 1073741824, 1)} GB；保持内存余量充足，别让浏览器把内存吃满")
    return out


class DeckCore:
    def __init__(self, base_dir: Path, web_port: int = 8765, web_dir=None):
        self.base_dir = Path(base_dir).resolve()
        self.web_dir = Path(web_dir).resolve() if web_dir else (self.base_dir / "web")
        self.data_dir = self.base_dir / "data"
        self.log_dir = self.data_dir / "logs"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.web_port = web_port

        self.settings_path = self.data_dir / "settings.json"
        self.draft_path = self.data_dir / "draft.json"
        self.preflight_path = self.data_dir / "preflight.json"
        self.managed_config_path = self.data_dir / "deck_config.json"
        self.api_key_path = self.data_dir / "api_key.txt"

        self.lock = threading.RLock()
        self.settings = self._load_settings()
        self.preflight = read_json(self.preflight_path, None)
        self.install = None
        self.installs = []
        self.models = []
        self.model_dirs = []
        self.draft = None

        # process / log state
        self.proc = None
        self.job = None
        self.run_state = "stopped"          # stopped | starting | running | stopping | error
        self.stop_requested = False
        self.exit_code = None
        self.error_message = ""
        self.error_detail = ""
        self.run_id = 0
        self.started_at = None
        self._log_fp = None
        self._log_path = ""
        self._log_lines = []
        self._log_seq = 0
        self._smi_cache = (0.0, [])
        self._updates_cache = (0.0, None)
        self._child_pids_cache = (0.0, set())
        self._gpu_baseline = {}
        self._ram_before_start = 0
        self._ram_idle_avail = 0
        self._update_progress = {"kind": "", "state": "idle", "message": "", "percent": 0, "path": ""}

        self.refresh_catalog(save=True)
        self._load_or_init_draft()
        # remember idle VRAM so a preflight during a run can estimate what stopping our own server frees
        try:
            for g in nvidia_smi_gpus():
                self._gpu_baseline[str(g["index"])] = g.get("mem_used_mib", 0)
        except Exception:
            pass

    # ----------------------------- persistence -----------------------------
    def _load_settings(self) -> dict:
        raw = read_json(self.settings_path, {}) or {}
        defaults = {
            "install_dir": "",
            "model_dirs": [],
            "python_exe": "",
            "cuda_bin": "",
            "external_config": "",
            "api_key": "",
            "theme": "dark",
            "update_mirror": "auto",
        }
        for k, v in defaults.items():
            raw.setdefault(k, v)
        if not isinstance(raw.get("model_dirs"), list):
            raw["model_dirs"] = []
        return raw

    def save_settings(self):
        write_json(self.settings_path, self.settings)

    def public_settings(self) -> dict:
        s = dict(self.settings)
        key = s.pop("api_key", "") or ""
        s["has_key"] = bool(key.strip())
        s["api_key_masked"] = (key[:4] + "…" + key[-4:]) if len(key) > 10 else ("•" * len(key) if key else "")
        return s

    # ------------------------------ discovery ------------------------------
    def _exe_name(self):
        return "basalt.exe" if IS_WIN else "basalt"

    def _normalize_install_dir(self, p):
        if not p:
            return None
        try:
            path = Path(str(p)).expanduser()
        except Exception:
            return None
        if path.is_file():
            path = path.parent.parent if path.parent.name.lower() == "bin" else path.parent
        if path.name.lower() == "bin":
            path = path.parent
        return path

    def _inspect_install(self, path):
        if not path:
            return None
        exe = path / "bin" / self._exe_name()
        if not exe.exists():
            return None
        code, out, err = run_cmd([str(exe), "--version"], timeout=6, cwd=str(path), env=self.build_env())
        v = parse_version(out + "\n" + err)
        return {
            "dir": str(path),
            "exe": str(exe),
            "version": version_str(v),
            "version_tuple": list(v),
            "bin_dir": str(path / "bin"),
            "has_venv": (path / ".venv").exists(),
        }

    def discover_installs(self) -> list:
        home = Path.home()
        candidates = []
        if self.settings.get("install_dir"):
            candidates.append(self.settings["install_dir"])
        if os.environ.get("BASALT_HOME"):
            candidates.append(os.environ["BASALT_HOME"])
        candidates.append(str(self.base_dir / "engine"))
        for pat in (
            str(self.base_dir / "engine" / "*"),
            "D:/Basalt",
            "C:/Basalt",
            str(home / "Apps" / "basalt*"),
            str(home / "Downloads" / "basalt*" / "basalt*"),
            str(home / "Downloads" / "basalt*"),
            str(home / "Desktop" / "basalt*"),
        ):
            try:
                matches = sorted(glob.glob(pat), reverse=True)
            except Exception:
                matches = []
            if pat.endswith("basalt*") or pat.endswith("basalt*/*") or "basalt*" in pat:
                candidates.extend(matches)
            elif Path(pat).exists():
                candidates.append(pat)

        seen = set()
        installs = []
        for c in candidates:
            path = self._normalize_install_dir(c)
            if not path:
                continue
            try:
                key = os.path.normcase(str(path.resolve()))
            except Exception:
                key = os.path.normcase(str(path))
            if key in seen:
                continue
            seen.add(key)
            info = self._inspect_install(path)
            if info:
                installs.append(info)
            if len(installs) >= 12:
                break
        return installs

    def _scan_model_dirs(self):
        dirs = []
        for d in self.settings.get("model_dirs") or []:
            if d:
                dirs.append(str(d))
        if not dirs:
            auto = []
            if self.install:
                auto.append(str(Path(self.install["dir"]) / "models"))
                auto.append(str(Path(self.install["dir"]).parent / "models"))
            auto.append("D:/Basalt/models")
            for d in auto:
                if Path(d).is_dir():
                    dirs.append(d)
        effective = []
        seen = set()
        for d in dirs:
            try:
                p = Path(d)
                if p.is_dir():
                    key = os.path.normcase(str(p.resolve()))
                    if key not in seen:
                        seen.add(key)
                        effective.append(str(p.resolve()))
            except Exception:
                continue
        return effective

    def _scan_models(self):
        models = []
        seen = set()
        for d in self.model_dirs:
            root = Path(d)
            files = []
            try:
                with os.scandir(root) as it:
                    for e in it:
                        if e.is_file() and e.name.lower().endswith(".basalt"):
                            files.append(Path(e.path))
                        elif e.is_dir() and not e.name.startswith("."):
                            try:
                                with os.scandir(e.path) as it2:
                                    for e2 in it2:
                                        if e2.is_file() and e2.name.lower().endswith(".basalt"):
                                            files.append(Path(e2.path))
                            except Exception:
                                pass
            except Exception:
                continue
            for f in sorted(files, key=lambda p: p.name.lower()):
                key = os.path.normcase(str(f))
                if key in seen:
                    continue
                seen.add(key)
                info = self._inspect_model_file(f)
                if info:
                    models.append(info)
        return models

    def _inspect_model_file(self, f: Path):
        try:
            st = f.stat()
        except Exception:
            return None
        name = f.name
        stem = f.stem
        prof = model_profile(stem)
        version, sections, part, extra = None, 0, 0, 0
        note = ""
        selectable = False
        try:
            with open(f, "rb") as fh:
                head = fh.read(64)
            if len(head) == 64:
                magic, version, sections, file_bytes, part, extra, _, _pack = BASALT_HEADER.unpack(head)
                if magic != BASALT_MAGIC:
                    note = "不是有效的 .basalt 文件"
                    version = None
                elif part > 1:
                    note = f"分卷 {part}/{extra + 1}，请选择 -01 文件"
                elif version not in (2, 3):
                    note = f"旧版格式 v{version}，需要转换"
                elif version == 3 and extra > 0:
                    # parts pack: check siblings
                    m = re.match(r"^(.*)-(\d{2})$", stem)
                    missing = []
                    if m:
                        base = m.group(1)
                        for i in range(2, extra + 2):
                            sib = f.parent / f"{base}-{i:02d}.basalt"
                            if not sib.exists():
                                missing.append(sib.name)
                    else:
                        missing = ["分卷命名不规范"]
                    selectable = not missing
                    note = f"分卷包 · 共 {extra + 1} 卷" if not missing else "缺少分卷：" + ", ".join(missing)
                else:
                    selectable = True
                    note = "单文件模型包"
            else:
                note = "文件过短，无法读取文件头"
        except Exception as e:
            note = f"读取失败：{e}"
        # 按模型文件真实能力修正画像：比如 Gemma-4-12B 的包是纯文本（没有 vision/mmproj），
        # 而 Gemma 4 没有 n-gram 表（不能传 --ple-io），这些不能只靠文件名猜。
        caps = read_model_caps(f) if selectable else None
        if caps and caps.get("known"):
            prof = dict(prof)
            prof["vision"] = bool(caps.get("vision"))
            prof["ple"] = bool(caps.get("ple"))
            prof["drafter"] = bool(caps.get("drafter"))
            if caps.get("kv"):
                prof["kv"] = list(caps["kv"])
                prof["kv_default"] = caps.get("kv_default") or caps["kv"][0]
        return {
            "path": str(f),
            "dir": str(f.parent),
            "file": name,
            "name": stem,
            "family": prof["family"],
            "label": prof["label"],
            "size_bytes": st.st_size,
            "size_text": human_bytes(st.st_size),
            "mtime": st.st_mtime,
            "modified": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
            "version": version,
            "sections": sections,
            "part": part,
            "parts": (extra + 1) if extra else 1,
            "selectable": selectable,
            "note": note,
            "profile": prof,
            "caps": ({k: v for k, v in caps.items() if k != "sections"} if caps else None),
        }

    def refresh_catalog(self, save=True):
        installs = self.discover_installs()
        self.installs = installs
        self.install = installs[0] if installs else None
        if save and self.install and not self.settings.get("install_dir"):
            self.settings["install_dir"] = self.install["dir"]
        if save and self.install and not self.settings.get("model_dirs"):
            auto = self._scan_model_dirs()
            if auto:
                self.settings["model_dirs"] = auto
        self.model_dirs = self._scan_model_dirs()
        self.models = self._scan_models()
        if save:
            self.save_settings()

    # ------------------------------- draft ---------------------------------
    def _default_draft(self):
        selectable = [m for m in self.models if m["selectable"]]
        preferred = None
        for want in ("swift-qwen4-35b-a3b-nvfp4", "qwen4-35b-a3b-nvfp4"):
            for m in selectable:
                if m["name"].lower() == want:
                    preferred = m
                    break
            if preferred:
                break
        if not preferred:
            q4 = [m for m in selectable if m["family"] == "Qwen4"]
            preferred = q4[0] if q4 else (selectable[0] if selectable else None)
        entries = []
        if preferred:
            prof = preferred["profile"]
            alias = prof["alias_hint"]
            entries.append({
                "model": preferred["path"],
                "alias": alias,
                "kv": prof["kv_default"],
                "max_context": 262144,
                "max_running": 1,
                "kv_pool": "on",
                "vision": "dynamic" if prof["vision"] else "off",
                "ple_io": "direct" if prof["ple"] else "",
                "idle_unload": 0,
                "gpu": "0",
                "gpu_mode": "",
                "spec": "",
                "drafter": "",
                "min_free_vram_mib": 0,
                "fit_max_tokens": False,
            })
        return {
            "models": entries,
            "engine": {"conversation_cache_mib": 0, "conversation_cache_disk_mib": 0,
                       "ram_reserve_mib": RAM_RESERVE_DEFAULT_MIB,
                       "vram_reserve_mib": VRAM_RESERVE_MIN_MIB},
            "server": {"host": "127.0.0.1", "port": 8080, "max_loaded_models": 1,
                       "max_queue": 0, "queue_timeout": 0, "web_port": 0},
            "start_model": entries[0]["alias"] if entries else "",
        }

    def _load_or_init_draft(self):
        raw = read_json(self.draft_path, None)
        if not isinstance(raw, dict) or "models" not in raw:
            raw = self._default_draft()
            write_json(self.draft_path, raw)
        self.draft = self.normalize_draft(raw)
        # 规范化可能修正了旧草稿里模型不支持的参数（例如纯文本 Gemma 的 vision、无 n-gram 表的 ple-io），写回磁盘
        try:
            if self.draft != raw:
                write_json(self.draft_path, self.draft)
        except Exception:
            pass

    def _as_int(self, v, default=0, lo=None, hi=None):
        try:
            if v is None or v == "":
                return default
            if isinstance(v, bool):
                return int(v)
            n = int(float(v))
        except Exception:
            return default
        if lo is not None:
            n = max(lo, n)
        if hi is not None:
            n = min(hi, n)
        return n

    def normalize_draft(self, raw: dict) -> dict:
        raw = raw if isinstance(raw, dict) else {}
        models_in = raw.get("models") if isinstance(raw.get("models"), list) else []
        models = []
        aliases = set()
        for m in models_in:
            if not isinstance(m, dict):
                continue
            path = str(m.get("model") or m.get("path") or "").strip()
            if not path:
                continue
            stem = Path(path).stem
            prof = model_profile(stem)
            alias = clean_alias(m.get("alias") or prof["alias_hint"]) or "model"
            base_alias = alias
            n = 2
            while alias.lower() in aliases:
                alias = f"{base_alias}-{n}"
                n += 1
            aliases.add(alias.lower())
            kv = str(m.get("kv") or prof["kv_default"]).strip()
            kv_pool = m.get("kv_pool", "on")
            if kv_pool is True or kv_pool in ("", None, "on", "true", True):
                kv_pool = "on"
            elif kv_pool is False:
                kv_pool = "full"
            elif isinstance(kv_pool, str):
                kv_pool = kv_pool.strip()
                if kv_pool.lower() in ("full",):
                    kv_pool = "full"
                elif kv_pool.lower() in ("on", "true", "auto"):
                    kv_pool = "on"
                else:
                    kv_pool = re.sub(r"\s+", "", kv_pool)
            else:
                kv_pool = "on"
            vision = str(m.get("vision") or "off").strip().lower()
            if vision not in ("off", "dynamic", "cpu"):
                vision = "off"
            ple_io = str(m.get("ple_io") or "").strip().lower()
            if ple_io not in ("direct", "ram"):
                ple_io = ""
            gpu = m.get("gpu", "0")
            if isinstance(gpu, (list, tuple)):
                gpu = ",".join(str(x) for x in gpu)
            gpu = str(gpu if gpu not in (None, "") else "0").replace(" ", "")
            entry = {
                "model": path,
                "alias": alias,
                "kv": kv,
                "max_context": self._as_int(m.get("max_context"), 32768, 1024, 4194304),
                "max_running": self._as_int(m.get("max_running"), 1, 1, 64),
                "kv_pool": kv_pool,
                "vision": vision,
                "ple_io": ple_io,
                "idle_unload": self._as_int(m.get("idle_unload"), 0, 0, 86400),
                "gpu": gpu,
                "gpu_mode": str(m.get("gpu_mode") or "").strip().lower(),
                "spec": str(m.get("spec") if m.get("spec") is not None else "").strip(),
                "drafter": str(m.get("drafter") or "").strip().lower(),
                "min_free_vram_mib": self._as_int(m.get("min_free_vram_mib"), 0, 0, 1048576),
                "fit_max_tokens": bool(m.get("fit_max_tokens", False)),
            }
            if entry["drafter"] not in ("", "dmtp", "dflash2", "mtp"):
                entry["drafter"] = ""
            if entry["gpu_mode"] not in ("", "peer", "split", "pool"):
                entry["gpu_mode"] = ""
            if entry["spec"] and not re.match(r"^\d+$", entry["spec"]):
                entry["spec"] = ""
            # 按模型文件真实能力兜底：不支持的参数直接去掉，避免启动时 "did not start: unknown argument"
            caps = read_model_caps(path)
            if caps and caps.get("known"):
                if not caps.get("ple"):
                    entry["ple_io"] = ""
                if not caps.get("vision"):
                    entry["vision"] = "off"
                if not caps.get("drafter"):
                    entry["drafter"] = ""
                if not caps.get("spec", True):
                    entry["spec"] = ""
                allowed_kv = caps.get("kv") or []
                if allowed_kv and str(entry["kv"]).lower() not in allowed_kv:
                    entry["kv"] = caps.get("kv_default") or allowed_kv[0]
            models.append(entry)

        eng_in = raw.get("engine") if isinstance(raw.get("engine"), dict) else {}
        engine = {
            "conversation_cache_mib": self._as_int(eng_in.get("conversation_cache_mib"), 0, 0, 1048576),
            "conversation_cache_disk_mib": self._as_int(eng_in.get("conversation_cache_disk_mib"), 0, 0, 4194304),
            "ram_reserve_mib": self._as_int(eng_in.get("ram_reserve_mib"), RAM_RESERVE_DEFAULT_MIB, 0, 1048576),
            # 显存预留至少 1024 MiB：0.8 掉速多半是显存被驱动换页，留 1G 余量能稳住速度
            "vram_reserve_mib": self._as_int(eng_in.get("vram_reserve_mib"), VRAM_RESERVE_MIN_MIB, VRAM_RESERVE_MIN_MIB, 1048576),
        }
        srv_in = raw.get("server") if isinstance(raw.get("server"), dict) else {}
        host = str(srv_in.get("host") or "127.0.0.1").strip() or "127.0.0.1"
        port = self._as_int(srv_in.get("port"), 8080, 1, 65535)
        web_port = self._as_int(srv_in.get("web_port"), 0, 0, 65535)
        if web_port == port:
            web_port = 0
        server = {
            "host": host,
            "port": port,
            "max_loaded_models": self._as_int(srv_in.get("max_loaded_models"), 1, 1, 16),
            "max_queue": self._as_int(srv_in.get("max_queue"), 0, 0, 100000),
            "queue_timeout": self._as_int(srv_in.get("queue_timeout"), 0, 0, 86400),
            "web_port": web_port,
        }
        # 启动时默认直接部署的模型（别名）：总览页/模型队列选中的模型会写到这里，生成配置时排到第一位
        aliases_in_order = [m["alias"] for m in models]
        start_model = str(raw.get("start_model") or "").strip()
        if start_model:
            hit = next((a for a in aliases_in_order if a.lower() == start_model.lower()), "")
            start_model = hit
        if not start_model:
            start_model = aliases_in_order[0] if aliases_in_order else ""
        return {"models": models, "engine": engine, "server": server, "start_model": start_model}

    def update_draft(self, raw: dict) -> dict:
        with self.lock:
            self.draft = self.normalize_draft(raw)
            write_json(self.draft_path, self.draft)
            if not self.settings.get("external_config"):
                self._write_managed_config()
            return self.draft

    def _write_managed_config(self):
        cfg = self.build_basalt_config(self.draft)
        write_json(self.managed_config_path, cfg)
        return cfg

    def build_basalt_config(self, draft: dict) -> dict:
        draft = self.normalize_draft(draft)
        cfg = {"version": 2, "models": []}
        engine = {}
        eng = draft["engine"]
        if eng.get("conversation_cache_mib", 0) > 0:
            engine["conversation-cache-mib"] = int(eng["conversation_cache_mib"])
        if eng.get("conversation_cache_disk_mib", 0) > 0:
            engine["conversation-cache-disk-mib"] = int(eng["conversation_cache_disk_mib"])
        engine["ram-reserve-mib"] = int(eng.get("ram_reserve_mib", RAM_RESERVE_DEFAULT_MIB))
        engine["vram-reserve-mib"] = max(VRAM_RESERVE_MIN_MIB, int(eng.get("vram_reserve_mib", VRAM_RESERVE_MIN_MIB)))
        if engine:
            cfg["engine"] = engine

        for m in draft["models"]:
            e = {
                "model": Path(m["model"]).as_posix(),
                "alias": m["alias"],
                "gpu": m["gpu"],
                "kv": m["kv"],
                "max-context": int(m["max_context"]),
                "max-running": int(m["max_running"]),
            }
            gpu_str = str(m["gpu"])
            if ("," in gpu_str or gpu_str.lower() == "all") and m.get("gpu_mode"):
                e["gpu-mode"] = m["gpu_mode"]
            if m["kv_pool"] and m["kv_pool"] != "on":
                e["kv-pool"] = m["kv_pool"]
            if m["vision"] and m["vision"] != "off":
                e["vision"] = m["vision"]
            if m["ple_io"]:
                e["ple-io"] = m["ple_io"]
            if m.get("idle_unload", 0) > 0:
                e["idle-unload"] = int(m["idle_unload"])
            if m.get("min_free_vram_mib", 0) > 0:
                e["min-free-vram-mib"] = int(m["min_free_vram_mib"])
            if m.get("spec"):
                e["spec"] = int(m["spec"])
            if m.get("drafter"):
                e["drafter"] = m["drafter"]
            if m.get("fit_max_tokens"):
                e["fit-max-tokens"] = True
            cfg["models"].append(e)

        # 启动时直接加载选中的模型：把 draft.start_model 对应的条目排到第一位（Basalt 启动时加载第一个条目）
        want = str(draft.get("start_model") or "").strip().lower()
        if want and len(cfg["models"]) > 1:
            idx = next((i for i, e in enumerate(cfg["models"]) if str(e.get("alias") or "").lower() == want), -1)
            if idx > 0:
                cfg["models"].insert(0, cfg["models"].pop(idx))

        s = draft["server"]
        server = {"host": s["host"], "port": int(s["port"])}
        if s.get("max_loaded_models", 1) > 1:
            server["max-loaded-models"] = int(s["max_loaded_models"])
        if s.get("max_queue", 0) > 0:
            server["max-queue"] = int(s["max_queue"])
        if s.get("queue_timeout", 0) > 0:
            server["queue-timeout"] = int(s["queue_timeout"])
        if s.get("web_port", 0) > 0 and s["web_port"] != s["port"]:
            server["web-port"] = int(s["web_port"])
        cfg["server"] = server
        return cfg

    def _draft_from_config(self, cfg: dict) -> dict:
        models = []
        for m in cfg.get("models") or []:
            if not isinstance(m, dict):
                continue
            path = str(m.get("model") or "")
            if not path:
                continue
            stem = Path(path).stem
            prof = model_profile(stem)
            kv_pool = m.get("kv-pool", "on")
            if kv_pool is True or kv_pool is None:
                kv_pool = "on"
            elif kv_pool is False:
                kv_pool = "full"
            models.append({
                "model": path,
                "alias": m.get("alias") or prof["alias_hint"],
                "kv": m.get("kv") or prof["kv_default"],
                "max_context": m.get("max-context", 8192),
                "max_running": m.get("max-running", 1),
                "kv_pool": str(kv_pool),
                "vision": m.get("vision", "off"),
                "ple_io": m.get("ple-io", ""),
                "idle_unload": m.get("idle-unload", 0),
                "gpu": str(m.get("gpu", "0")),
                "gpu_mode": m.get("gpu-mode", ""),
                "spec": str(m.get("spec", "") if m.get("spec") is not None else ""),
                "drafter": m.get("drafter", ""),
                "min_free_vram_mib": m.get("min-free-vram-mib", 0),
                "fit_max_tokens": bool(m.get("fit-max-tokens", False)),
            })
        eng = cfg.get("engine") or {}
        server = cfg.get("server") or {}
        return self.normalize_draft({
            "models": models,
            "engine": {
                "conversation_cache_mib": eng.get("conversation-cache-mib", 0),
                "conversation_cache_disk_mib": eng.get("conversation-cache-disk-mib", 0),
                "ram_reserve_mib": eng.get("ram-reserve-mib", RAM_RESERVE_DEFAULT_MIB),
                "vram_reserve_mib": eng.get("vram-reserve-mib", VRAM_RESERVE_MIN_MIB),
            },
            "server": {
                "host": server.get("host", "127.0.0.1"),
                "port": server.get("port", 8080),
                "max_loaded_models": server.get("max-loaded-models", 1),
                "max_queue": server.get("max-queue", 0),
                "queue_timeout": server.get("queue-timeout", 0),
                "web_port": server.get("web-port", 0),
            },
        })

    def import_external_config(self, path: str = "") -> dict:
        path = (path or self.settings.get("external_config") or "").strip()
        if not path:
            raise ValueError("请填写配置文件路径")
        p = Path(path)
        if not p.exists():
            raise ValueError(f"找不到配置文件：{path}")
        try:
            cfg = loads_jsonc(p.read_text(encoding="utf-8-sig"))
        except Exception as e:
            raise ValueError(f"配置文件不是有效的 JSON：{e}")
        if not isinstance(cfg, dict) or not isinstance(cfg.get("models"), list):
            raise ValueError("不是 Basalt v2 配置（缺少 models 列表）")
        # make model paths absolute relative to the config file for the managed draft
        for m in cfg["models"]:
            if isinstance(m, dict) and m.get("model") and not Path(str(m["model"])).is_absolute():
                m["model"] = str((p.parent / str(m["model"])).resolve())
        draft = self._draft_from_config(cfg)
        self.settings["external_config"] = ""
        self.save_settings()
        self.update_draft(draft)
        return self.draft

    def config_info(self) -> dict:
        ext = (self.settings.get("external_config") or "").strip()
        if ext:
            p = Path(ext)
            if p.exists():
                try:
                    cfg = loads_jsonc(p.read_text(encoding="utf-8-sig"))
                    return {"mode": "external", "path": str(p), "config": cfg, "error": ""}
                except Exception as e:
                    return {"mode": "external", "path": str(p), "config": None, "error": str(e)}
            return {"mode": "external", "path": str(p), "config": None, "error": "配置文件不存在"}
        cfg = self.build_basalt_config(self.draft)
        return {"mode": "managed", "path": str(self.managed_config_path), "config": cfg, "error": ""}

    def _active_server_settings(self):
        info = self.config_info()
        cfg = info.get("config") or {}
        srv = cfg.get("server") if isinstance(cfg.get("server"), dict) else {}
        host = str(srv.get("host") or "127.0.0.1")
        port = self._as_int(srv.get("port"), 8080, 1, 65535)
        web_port = self._as_int(srv.get("web-port"), 0, 0, 65535)
        cfg_path = info.get("path") or str(self.managed_config_path)
        return info, cfg, host, port, web_port, cfg_path

    def base_url(self):
        _, _, host, port, _, _ = self._active_server_settings()
        h = "127.0.0.1" if host in ("0.0.0.0", "::", "*") else host
        return f"http://{h}:{port}"

    # ------------------------------ environment ----------------------------
    def build_env(self) -> dict:
        env = os.environ.copy()
        prep = []
        if self.settings.get("cuda_bin"):
            prep.append(str(self.settings["cuda_bin"]))
        if self.install:
            inst = Path(self.install["dir"])
            prep += [str(inst / "bin"), str(inst), str(inst / ".venv" / "Scripts"), str(inst / ".venv" / "bin")]
        if self.settings.get("python_exe"):
            prep.append(str(Path(self.settings["python_exe"]).parent))
        for base in ("C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA", "C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA"):
            for d in sorted(glob.glob(base + "/v13*/bin/x64"), reverse=True):
                prep.append(d)
            for d in sorted(glob.glob(base + "/v13*/bin"), reverse=True):
                prep.append(d)
        # keep order, drop empties
        seen = set()
        final = []
        for p in prep:
            if p and p not in seen:
                seen.add(p)
                final.append(p)
        # 过滤掉会拦截/劫持子进程的沙盒 shim 目录（如 sandbox-center-runtime-kit\shim\safe-bin），
        # 它们会让 basalt.exe 内部再拉起的 python 子进程异常退出（无输出、exit 5）。
        raw_path = env.get("PATH", "")
        kept_path = []
        for seg in raw_path.split(os.pathsep):
            if not seg:
                continue
            low = seg.lower().replace("/", "\\")
            if "sandbox-center-runtime-kit" in low or low.endswith("\\shim\\safe-bin"):
                continue
            kept_path.append(seg)
        env["PATH"] = os.pathsep.join(final + kept_path)
        # 外部 PYTHONPATH/PYTHONHOME 会干扰 Basalt 自带的 Python 启动器，清掉更稳
        for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP", "PYTHONNOUSERSITE"):
            env.pop(k, None)
        env["PYTHONUTF8"] = "1"
        env["PYTHONUNBUFFERED"] = "1"
        env["NO_COLOR"] = "1"
        env["TERM"] = "dumb"
        return env

    def capabilities(self) -> dict:
        v = tuple(self.install["version_tuple"]) if self.install else (0, 0, 0)
        return {
            "gpu_plan": v >= (0, 8, 0),
            "doctor_json": v >= (0, 8, 0),
            "config_check": v >= (0, 8, 0),
            "multi_model": v >= (0, 8, 0),
            "kv_pool": v >= (0, 8, 0),
            "separate_web_port": v >= (0, 8, 0),
        }

    # ------------------------------- logging -------------------------------
    def _add_log(self, text: str, level: str = "info", source: str = "deck"):
        text = strip_ansi(str(text)).rstrip("\r\n")
        if not text.strip():
            return
        if level == "auto":
            low = text.lower()
            if any(k in low for k in ("error", "failed", "refused", "traceback", "exception", "fatal", "cuda error")):
                level = "error"
            elif any(k in low for k in ("warn", "warning", "short", "not parked")):
                level = "warn"
            elif any(k in low for k in ("ready", "loaded", "serving", "listening")):
                level = "ok"
            else:
                level = "info"
        with self.lock:
            self._log_seq += 1
            item = {"seq": self._log_seq, "t": now_ts(), "level": level, "text": text, "source": source}
            self._log_lines.append(item)
            if len(self._log_lines) > 6000:
                self._log_lines = self._log_lines[-4500:]
            fp = self._log_fp
        if fp:
            try:
                fp.write(f"{datetime.now().strftime('%H:%M:%S')} {text}\n")
                fp.flush()
            except Exception:
                pass

    def get_logs(self, after=None, limit=1200):
        with self.lock:
            lines = list(self._log_lines)
            run_id = self.run_id
            log_file = self._log_path
            last_seq = self._log_seq
        if after is None:
            sel = lines[-400:]
        else:
            try:
                after = int(after)
            except Exception:
                after = 0
            sel = [x for x in lines if x["seq"] > after][-limit:]
        return {"lines": sel, "last_seq": last_seq, "run_id": run_id, "log_file": log_file}

    # ------------------------------ Basalt HTTP ----------------------------
    def _headers(self, json_body=True):
        h = {"Accept": "application/json", "User-Agent": f"BasaltDeck/{APP_VERSION}"}
        if json_body:
            h["Content-Type"] = "application/json"
        key = (self.settings.get("api_key") or "").strip()
        if key:
            h["Authorization"] = f"Bearer {key}"
            h["x-api-key"] = key
        return h

    def _http_json(self, path, method="GET", body=None, timeout=2.0, base=None):
        url = (base or self.base_url()) + path
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=self._headers(), method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                try:
                    return {"ok": True, "status": r.status, "json": json.loads(raw.decode("utf-8", errors="replace"))}
                except Exception:
                    return {"ok": True, "status": r.status, "json": None, "text": raw.decode("utf-8", errors="replace")}
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                js = json.loads(raw.decode("utf-8", errors="replace"))
            except Exception:
                js = None
            return {"ok": False, "status": e.code, "json": js, "text": raw.decode("utf-8", errors="replace")[:500]}
        except Exception as e:
            return {"ok": False, "status": 0, "error": str(e)}

    def _health(self, base=None, timeout=0.8):
        r = self._http_json("/health", timeout=timeout, base=base)
        if r.get("ok") and isinstance(r.get("json"), dict) and r["json"].get("service") == "basalt":
            return r["json"]
        if r.get("status") == 401:
            return {"_auth_error": True}
        return None

    # --------------------------- process control ---------------------------
    def _port_open(self, port, host="127.0.0.1", timeout=0.4):
        try:
            with socket.create_connection((host, int(port)), timeout=timeout):
                return True
        except Exception:
            return False

    def _friendly_exit(self, code):
        if code == 78:
            return "启动被拒绝：当前内存、上下文或槽位放不下（退出码 78）。请降低上下文/并发，或先运行内存预检。"
        if code == 2:
            return "启动失败（退出码 2）：模型检查未通过或没有可用模型，请查看日志中的第一条错误。"
        if code == 1:
            return "启动失败（退出码 1）：请查看服务日志定位原因。"
        if code == 127:
            return "找不到 Basalt 可执行文件，请在设置中重新检测引擎目录。"
        return f"Basalt 进程异常退出（退出码 {code}），请查看服务日志。"

    def _spawn(self, cfg_path: str):
        exe = self.install["exe"]
        cmd = [exe, "serve", "--config", cfg_path]
        key = (self.settings.get("api_key") or "").strip()
        if key:
            try:
                self.api_key_path.write_text(key + "\n", encoding="utf-8")
            except Exception:
                pass
            cmd += ["--api-key-file", str(self.api_key_path)]

        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        self._log_path = str(self.log_dir / f"service-{ts}.log")
        try:
            self._log_fp = open(self._log_path, "a", encoding="utf-8", errors="replace")
        except Exception:
            self._log_fp = None
        with self.lock:
            self._log_lines = []
            self._log_seq = 0
            self.run_id += 1
            self.exit_code = None
            self.error_message = ""
            self.error_detail = ""
            self.stop_requested = False
            self.started_at = now_ts()
            self.run_state = "starting"
        self._add_log(f"$ {' '.join(cmd)}", "info", "deck")
        self._add_log(f"工作目录：{self.install['dir']}", "info", "deck")
        try:
            self._ram_before_start = int(system_ram_mib().get("available_mib") or 0)
        except Exception:
            self._ram_before_start = 0
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=self.install["dir"],
                env=self.build_env(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP,
            )
        except Exception as e:
            with self.lock:
                self.run_state = "error"
                self.error_message = f"无法启动 Basalt：{e}"
            self._add_log(self.error_message, "error", "deck")
            raise
        job = _WinJob()
        if job.handle:
            job.assign(proc)
        with self.lock:
            self.proc = proc
            self.job = job
            self.run_state = "running"
        threading.Thread(target=self._pump, args=(proc.stdout, "stdout"), daemon=True).start()
        threading.Thread(target=self._pump, args=(proc.stderr, "stderr"), daemon=True).start()
        threading.Thread(target=self._watch, args=(proc, self.run_id), daemon=True).start()
        return proc

    def _pump(self, stream, source):
        try:
            for raw in iter(stream.readline, b""):
                text = raw.decode("utf-8", errors="replace")
                self._add_log(text, "auto", source)
        except Exception:
            pass
        finally:
            try:
                stream.close()
            except Exception:
                pass

    def _watch(self, proc, run_id):
        rc = proc.wait()
        time.sleep(0.15)
        with self.lock:
            if run_id != self.run_id:
                return
            stop_req = self.stop_requested
            self.exit_code = rc
            if self.job:
                self.job.close()
                self.job = None
            if stop_req or rc == 0:
                self.run_state = "stopped"
                if stop_req:
                    self.error_message = ""
                elif rc == 0:
                    self.error_message = "服务已退出"
            else:
                self.run_state = "error"
                self.error_message = self._friendly_exit(rc)
            # last error-ish lines for detail
            errs = [x["text"] for x in self._log_lines if x["level"] == "error"]
            self.error_detail = errs[-1] if errs else ""
            fp = self._log_fp
            self._log_fp = None
        if fp:
            try:
                fp.close()
            except Exception:
                pass
        if stop_req:
            self._add_log(f"服务已停止（退出码 {rc}）", "info", "deck")
        elif rc != 0:
            self._add_log(self.error_message + (f" · {self.error_detail}" if self.error_detail else ""), "error", "deck")
        else:
            self._add_log("Basalt 进程已退出", "info", "deck")

    def _resolve_model_alias(self, model):
        """把别名 / 序号 / 模型文件名解析成草稿里的模型别名；找不到返回空串。"""
        s = str(model if model is not None else "").strip()
        if not s:
            return ""
        models = (self.draft or {}).get("models") or []
        if s.isdigit():
            i = int(s)
            if 0 <= i < len(models):
                return str(models[i].get("alias") or "")
        low = s.lower()
        for m in models:
            if str(m.get("alias") or "").lower() == low:
                return str(m.get("alias") or "")
        for m in models:
            if Path(str(m.get("model") or "")).name.lower() == low:
                return str(m.get("alias") or "")
        return ""

    def start_service(self, draft_override=None, model=None) -> dict:
        if draft_override is not None:
            self.update_draft(draft_override)
        with self.lock:
            if self.proc is not None and self.proc.poll() is None:
                return {"ok": False, "message": "Basalt 服务已经在运行了"}
        if not self.install:
            return {"ok": False, "message": "没有找到 Basalt 引擎。请到「设置」里选择包含 bin\\basalt.exe 的目录。"}

        # 直接部署选中的模型：写入 draft.start_model，生成配置时它会排到第一位，Basalt 启动即加载它
        if model is not None and str(model).strip() != "":
            picked = self._resolve_model_alias(model)
            if not picked:
                return {"ok": False, "message": f"没有找到这个模型：{model}"}
            if str(self.draft.get("start_model") or "") != picked:
                d = dict(self.draft)
                d["start_model"] = picked
                self.update_draft(d)

        # 自动剔除文件已不存在的模型条目：一个失效条目不该卡住整个启动
        skipped = []
        entries_now = [m for m in (self.draft.get("models") or []) if isinstance(m, dict)]
        missing_idx = [i for i, m in enumerate(entries_now)
                       if str(m.get("model") or "") and not Path(str(m.get("model"))).exists()]
        if missing_idx:
            cur_start = str(self.draft.get("start_model") or "").lower()
            for i in missing_idx:
                m = entries_now[i]
                if str(m.get("alias") or "").lower() == cur_start:
                    return {"ok": False, "message": f"模型文件不存在：{m.get('model')}"}
            keep = [m for i, m in enumerate(entries_now) if i not in missing_idx]
            if not keep:
                return {"ok": False, "message": f"模型文件不存在：{entries_now[missing_idx[0]].get('model')}"}
            skipped = [str(entries_now[i].get("alias") or Path(str(entries_now[i].get("model") or "")).name)
                       for i in missing_idx]
            d = dict(self.draft)
            d["models"] = keep
            self.update_draft(d)

        info, cfg, host, port, web_port, cfg_path = self._active_server_settings()
        if info.get("mode") == "external":
            if info.get("error") or not isinstance(cfg, dict):
                return {"ok": False, "message": "外部配置文件无法读取：" + (info.get("error") or "格式错误")}
        else:
            cfg = self._write_managed_config()
            cfg_path = str(self.managed_config_path)
        models = cfg.get("models") if isinstance(cfg.get("models"), list) else []
        if not models:
            return {"ok": False, "message": "还没有配置任何模型。请到「模型与预设」添加一个 .basalt 模型。"}
        cfg_dir = Path(cfg_path).parent
        for m in models:
            if not isinstance(m, dict) or not m.get("model"):
                return {"ok": False, "message": "配置里有模型条目缺少 model 字段"}
            mp = Path(str(m["model"]))
            if not mp.is_absolute():
                mp = (cfg_dir / mp).resolve()
            if not mp.exists():
                return {"ok": False, "message": f"模型文件不存在：{mp}"}

        key = (self.settings.get("api_key") or "").strip()
        if host not in ("127.0.0.1", "localhost", "::1") and not key:
            return {"ok": False, "message": "监听局域网/公网地址前必须设置 API Key，请先到「设置 → 访问密钥」生成密钥。"}
        if self._port_open(port):
            h = self._health(base=f"http://127.0.0.1:{port}", timeout=1.0)
            if h and not h.get("_auth_error"):
                return {"ok": False, "external": True,
                        "message": f"端口 {port} 上已有一个 Basalt 服务在运行（不是由本工具启动的）。已切换为外部监控；如需重启，请先停止它。"}
            return {"ok": False, "message": f"端口 {port} 已被其他程序占用，请在「模型与预设 → 服务设置」换一个端口。"}

        if self.capabilities().get("config_check"):
            cc = self.run_config_check(cfg_path)
            if cc and cc.get("ok") is False and cc.get("errors"):
                first = cc["errors"][0]
                return {"ok": False, "message": f"配置检查未通过：{first.get('path', '')} {first.get('message', '')}".strip(),
                        "config_check": cc}

        start_alias = str((models[0].get("alias") if models else "") or "")
        try:
            proc = self._spawn(cfg_path)
        except Exception as e:
            return {"ok": False, "message": f"无法启动 Basalt：{e}"}
        msg = f"启动指令已发出，正在加载 {start_alias}…" if start_alias else "启动指令已发出，正在加载模型…"
        if skipped:
            msg += f"（已自动跳过 {len(skipped)} 个找不到文件的模型：{'、'.join(skipped)}）"
        return {"ok": True, "message": msg,
                "model": start_alias, "pid": proc.pid,
                "run_id": self.run_id, "base_url": self.base_url(), "skipped": skipped}

    def _find_listening_pid(self, port):
        code, out, _ = run_cmd(["netstat", "-ano", "-p", "tcp"], timeout=4) if IS_WIN else (0, "", "")
        if code == 0:
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 5 and parts[0].upper() == "TCP" and parts[3].upper() == "LISTENING":
                    local = parts[1]
                    if local.rsplit(":", 1)[-1] == str(port):
                        try:
                            return int(parts[4])
                        except Exception:
                            pass
        return None

    def stop_service(self, force_external=False) -> dict:
        with self.lock:
            proc = self.proc
            alive = proc is not None and proc.poll() is None
        if alive:
            with self.lock:
                self.stop_requested = True
                self.run_state = "stopping"
                job = self.job
            self._add_log("正在停止 Basalt 服务…", "info", "deck")
            if job and job.handle:
                job.terminate(1)
            else:
                if IS_WIN:
                    run_cmd(["taskkill", "/PID", str(proc.pid), "/T", "/F"], timeout=8)
                else:
                    try:
                        proc.terminate()
                    except Exception:
                        pass
            try:
                proc.wait(timeout=8)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
            return {"ok": True, "message": "服务已停止，显存与内存已释放"}

        # not our process: maybe an external Basalt server
        _, _, _, port, _, _ = self._active_server_settings()
        h = self._health(base=f"http://127.0.0.1:{port}", timeout=0.8)
        if h and not h.get("_auth_error"):
            if not force_external:
                return {"ok": False, "needs_confirm": True,
                        "message": f"端口 {port} 上的 Basalt 服务不是由 Basalt Deck 启动的，停止它会结束对应进程树。"}
            pid = self._find_listening_pid(port)
            if not pid:
                return {"ok": False, "message": "检测到外部 Basalt 服务，但无法定位监听进程，请在任务管理器中手动结束。"}
            if IS_WIN:
                run_cmd(["taskkill", "/PID", str(pid), "/T", "/F"], timeout=8)
            time.sleep(0.6)
            still = self._health(base=f"http://127.0.0.1:{port}", timeout=0.8)
            if still:
                return {"ok": False, "message": "已尝试结束外部服务，但它仍在响应，请手动检查。"}
            return {"ok": True, "message": "外部 Basalt 服务已停止"}
        with self.lock:
            self.run_state = "stopped"
            self.error_message = ""
        return {"ok": True, "message": "服务当前没有在运行"}

    def restart_service(self, draft_override=None, model=None) -> dict:
        # If an external server holds the port, ask the UI to confirm a stop first.
        st = self.status()
        cur = st["service"].get("model")
        if st["service"]["state"] not in ("stopped", "error"):
            if st["service"]["owned"]:
                self.stop_service()
                time.sleep(0.5)
            else:
                return {"ok": False, "needs_confirm": True,
                        "message": "当前是外部启动的 Basalt 服务，重启需要先停止它。"}
        # 重启默认仍部署刚才那个模型（除非显式指定了别的）
        if model is None and cur:
            model = self._resolve_model_alias(cur) or None
        return self.start_service(draft_override, model=model)

    # ------------------------------ preflight ------------------------------
    def run_doctor(self, config_path=None, model_dir=None) -> dict:
        if not self.install:
            return {"ok": False, "error": "未找到 Basalt 引擎", "checks": []}
        exe = self.install["exe"]
        args = [exe, "doctor", "--json"]
        if config_path:
            args += ["--config", str(config_path)]
        if model_dir:
            args += ["--models-dir", str(model_dir)]
        code, out, err = run_cmd(args, timeout=25, cwd=self.install["dir"], env=self.build_env())
        text = out.strip()
        data = None
        if text:
            try:
                data = json.loads(text)
            except Exception:
                s, e = text.find("{"), text.rfind("}")
                if s >= 0 and e > s:
                    try:
                        data = json.loads(text[s:e + 1])
                    except Exception:
                        data = None
        if not isinstance(data, dict):
            return {"ok": False, "error": (err or out or "doctor 没有返回 JSON").strip()[:800], "checks": [],
                    "exit_code": code}
        data["_exit_code"] = code
        if err.strip():
            data["_stderr"] = err.strip()[:500]
        return data

    def run_config_check(self, cfg_path) -> dict:
        if not self.install or not self.capabilities().get("config_check"):
            return {"ok": True, "errors": [], "skipped": True}
        code, out, err = run_cmd([self.install["exe"], "config", "check", str(cfg_path), "--json"],
                                 timeout=15, cwd=self.install["dir"], env=self.build_env())
        text = out.strip()
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                data["_exit_code"] = code
                return data
        except Exception:
            pass
        return {"ok": False, "errors": [{"path": "config", "message": (err or out or "config check 执行失败").strip()[:500]}],
                "_exit_code": code, "_debug": {"stdout": out[:400], "stderr": err[:400],
                                               "env_path": str(self.build_env().get("PATH", ""))[:300]}}

    def _descendants(self):
        with self.lock:
            proc = self.proc
        if not proc:
            return set()
        now = time.time()
        if now - self._child_pids_cache[0] < 0.8:
            return self._child_pids_cache[1]
        pids = descendant_pids(proc.pid)
        self._child_pids_cache = (now, pids)
        return pids

    def service_gpu_memory_mib(self, gpu_index=None):
        """Estimate VRAM held by our running engine, for --plan-reclaim-mib.

        Windows' WDDM driver reports [N/A] for per-process memory, so we subtract the idle
        baseline captured while no server was running from the card's current used memory.
        """
        with self.lock:
            proc = self.proc
            alive = proc is not None and proc.poll() is None
        if not alive:
            return 0
        idx = str(gpu_index if gpu_index is not None else 0)
        for g in nvidia_smi_gpus():
            if str(g.get("index")) == idx:
                used = int(g.get("mem_used_mib") or 0)
                base = int(self._gpu_baseline.get(idx, 0))
                return max(0, used - base)
        return 0

    def service_ram_mib(self):
        """Estimate host RAM held by our own running engine (freed when it is replaced)."""
        with self.lock:
            proc = self.proc
            alive = proc is not None and proc.poll() is None
            base = int(self._ram_before_start or 0)
        if not alive or base <= 0:
            return 0
        try:
            avail = int(system_ram_mib().get("available_mib") or 0)
        except Exception:
            return 0
        # free RAM can also grow/shrink for unrelated reasons; keep it inside sane bounds
        return max(0, min(base - avail, base))

    def _plan_args(self, entry, engine=None, gpu_plan=True):
        exe = self.install["exe"]
        args = [exe, "--model", str(entry["model"]), "--serve"]
        if gpu_plan:
            args.append("--gpu-plan")
        args += ["--kv", str(entry["kv"]), "--max-context", str(entry["max_context"]),
                 "--gpu", str(entry["gpu"]), "--max-running", str(entry["max_running"])]
        gpu_str = str(entry["gpu"])
        if ("," in gpu_str or gpu_str.lower() == "all") and entry.get("gpu_mode"):
            args += ["--gpu-mode", entry["gpu_mode"]]
        if entry.get("kv_pool") and entry["kv_pool"] != "on":
            args += ["--kv-pool", str(entry["kv_pool"])]
        if entry.get("ple_io"):
            args += ["--ple-io", entry["ple_io"]]
        if entry.get("spec"):
            args += ["--spec", str(entry["spec"])]
        if entry.get("drafter"):
            args += ["--drafter", str(entry["drafter"])]
        eng = engine if isinstance(engine, dict) else (self.draft.get("engine", {}) if isinstance(self.draft, dict) else {})
        vram_res = max(VRAM_RESERVE_MIN_MIB, int(eng.get("vram_reserve_mib", VRAM_RESERVE_MIN_MIB) or 0))
        ram_res = int(eng.get("ram_reserve_mib", RAM_RESERVE_DEFAULT_MIB) or 0)
        args += ["--vram-reserve-mib", str(vram_res)]
        if ram_res != RAM_RESERVE_DEFAULT_MIB:
            args += ["--ram-reserve-mib", str(ram_res)]
        return args

    def run_preflight(self, req: dict) -> dict:
        req = req or {}
        draft_raw = req.get("draft")
        if isinstance(draft_raw, dict):
            draft = self.normalize_draft(draft_raw)
        else:
            draft = self.draft
        idx = self._as_int(req.get("model_index"), 0, 0, 99)
        if not draft.get("models"):
            raise ValueError("还没有配置模型，无法预检")
        if idx >= len(draft["models"]):
            idx = 0
        entry = draft["models"][idx]
        model_path = Path(entry["model"])
        if not model_path.exists():
            raise ValueError(f"模型文件不存在：{model_path}")

        cfg = self.build_basalt_config(draft)
        pre_cfg_path = self.data_dir / "preflight_config.json"
        write_json(pre_cfg_path, cfg)
        model_dir = str(model_path.parent)
        caps = self.capabilities()

        doctor = None
        config_check = None
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
            f_doc = ex.submit(self.run_doctor, str(pre_cfg_path), model_dir) if caps.get("doctor_json") else None
            f_cc = ex.submit(self.run_config_check, str(pre_cfg_path)) if caps.get("config_check") else None
            if f_doc:
                doctor = f_doc.result()
            if f_cc:
                config_check = f_cc.result()

        plan = None
        plan_err = ""
        command = ""
        reclaim_used = 0
        if caps.get("gpu_plan"):
            args = self._plan_args(entry, draft.get("engine"), gpu_plan=True)
            # If our own server holds VRAM, tell the planner it will be reclaimed (0.8 feature).
            gpu_list = [g.strip() for g in str(entry["gpu"]).split(",") if g.strip() and g.strip() != "all"]
            if len(gpu_list) == 1 and str(entry["gpu"]).lower() != "all":
                mib = self.service_gpu_memory_mib(gpu_list[0])
                if mib > 0:
                    args += ["--plan-reclaim-mib", f"{gpu_list[0]}:{mib}"]
                    reclaim_used = mib
            command = subprocess.list2cmdline(args)
            code, out, err = run_cmd(args, timeout=60, cwd=self.install["dir"], env=self.build_env())
            text = out.strip()
            parsed = None
            if text:
                try:
                    parsed = json.loads(text)
                except Exception:
                    s, e = text.find("{"), text.rfind("}")
                    if s >= 0 and e > s:
                        try:
                            parsed = json.loads(text[s:e + 1])
                        except Exception:
                            parsed = None
            if isinstance(parsed, dict):
                plan = parsed
                plan["_exit_code"] = code
                if err.strip():
                    plan["_stderr"] = err.strip()[:600]
            else:
                plan_err = (err or out or "gpu-plan 没有返回 JSON").strip()[:800]
        else:
            plan_err = "当前 Basalt 版本低于 0.8.0，不支持 --gpu-plan 内存预检"

        issues = []
        if doctor:
            for c in doctor.get("checks") or []:
                if c.get("status") == "fail":
                    issues.append({"source": "doctor", "id": c.get("id"), "message": c.get("message")})
            if not doctor.get("ok") and not any(i["source"] == "doctor" for i in issues):
                issues.append({"source": "doctor", "id": "doctor", "message": doctor.get("error") or "doctor 检查未通过"})
        elif caps.get("doctor_json") is False:
            pass
        if config_check and config_check.get("ok") is False:
            for e in config_check.get("errors") or []:
                issues.append({"source": "config", "id": e.get("path"), "message": e.get("message")})
        mem = (plan or {}).get("memory") if isinstance(plan, dict) else None
        verdict = None
        if isinstance(mem, dict):
            verdict = mem.get("verdict")
            if verdict == "no":
                issues.append({"source": "plan", "id": "memory", "message": friendly_plan_why(mem.get("why") or "", mem), "raw": mem.get("why") or ""})
        if plan_err:
            issues.append({"source": "plan", "id": "gpu_plan", "message": plan_err})
        if isinstance(plan, dict) and plan.get("error"):
            issues.append({"source": "plan", "id": "error", "message": plan.get("error")})

        # Preflighting a replacement while our own server is running: the planner sees the RAM the
        # running engine holds. --plan-reclaim-mib only covers VRAM, so account for host RAM here.
        ram_reclaim = 0
        adjusted = False
        if (verdict == "no" and isinstance(mem, dict) and len(issues) == 1
                and issues[0].get("source") == "plan" and issues[0].get("id") == "memory"
                and "of RAM" in str(issues[0].get("raw") or issues[0].get("message") or "")):
            reclaim_ram = self.service_ram_mib()
            host = mem.get("host") if isinstance(mem.get("host"), dict) else {}
            need = int(host.get("total") or 0)
            avail = int(host.get("available") or 0)
            if reclaim_ram > 0 and need > 0 and (avail + reclaim_ram * 1048576) >= need:
                ram_reclaim = reclaim_ram
                adjusted = True
                verdict = "ram"
                issues = []
                mem["verdict"] = "ram"
                mem["reclaimed_ram"] = ram_reclaim * 1048576
                mem["why"] = ""

        ok = len(issues) == 0 and verdict in ("fits", "ram")
        if ok:
            level = verdict
        elif verdict == "no" or (plan and plan.get("error")) or plan_err:
            level = "blocked"
        else:
            level = "blocked" if issues else "error"
        advice = plan_advice(plan, entry)
        if adjusted:
            advice.insert(0, f"当前 Deck 启动的服务占着约 {round(ram_reclaim / 1024)} GB 内存；这次预检已按「替换它、旧服务先退出」来估算，所以内存是够的。想更精确可以先停掉服务再预检。")
        result = {
            "timestamp": now_ts(),
            "time_text": iso_now(),
            "ok": ok,
            "level": level,
            "verdict": verdict,
            "issues": issues,
            "advice": advice,
            "adjusted": adjusted,
            "ram_reclaim_mib": ram_reclaim,
            "params": {
                "model_index": idx,
                "model": entry["model"],
                "alias": entry["alias"],
                "kv": entry["kv"],
                "max_context": entry["max_context"],
                "max_running": entry["max_running"],
                "kv_pool": entry["kv_pool"],
                "vision": entry["vision"],
                "ple_io": entry["ple_io"],
                "gpu": entry["gpu"],
                "gpu_mode": entry.get("gpu_mode", ""),
                "engine": draft.get("engine", {}),
            },
            "doctor": doctor,
            "config_check": config_check,
            "plan": plan,
            "plan_error": plan_err,
            "command": command,
            "reclaim_mib": reclaim_used,
            "config": cfg,
        }
        with self.lock:
            self.preflight = result
            write_json(self.preflight_path, result)
        return result

    # ------------------------------- status --------------------------------
    def _smi(self):
        now = time.time()
        if now - self._smi_cache[0] > 1.5:
            self._smi_cache = (now, nvidia_smi_gpus())
        return self._smi_cache[1]

    def status(self) -> dict:
        info, cfg, host, port, web_port, cfg_path = self._active_server_settings()
        base = self.base_url()
        health = self._health(base=base, timeout=0.8)
        auth_error = False
        if health and health.get("_auth_error"):
            auth_error = True
            health = None
        status_res = metrics_res = None
        if health is not None:
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                f1 = ex.submit(self._http_json, "/v1/status", "GET", None, 1.5, base)
                f2 = ex.submit(self._http_json, "/metrics", "GET", None, 1.8, base)
                r1, r2 = f1.result(), f2.result()
            if r1.get("ok") and isinstance(r1.get("json"), dict):
                status_res = r1["json"]
            if r2.get("ok") and isinstance(r2.get("json"), dict):
                metrics_res = r2["json"]

        with self.lock:
            proc = self.proc
            proc_alive = proc is not None and proc.poll() is None
            run_state = self.run_state
            error_message = self.error_message
            error_detail = self.error_detail
            exit_code = self.exit_code
            started_at = self.started_at
            run_id = self.run_id
            log_file = self._log_path
            recent = list(self._log_lines[-6:])
            last_seq = self._log_seq

        owned = proc_alive
        state = "stopped"
        if proc_alive:
            if health:
                if health.get("loaded"):
                    state = "ready"
                elif health.get("loading"):
                    state = "loading"
                else:
                    state = "starting"
            else:
                state = "starting" if run_state != "stopping" else "stopping"
        elif health:
            # A server we did not start: keep it marked "external" so the UI says it is only monitored.
            state = "loading" if health.get("loading") else "external"
        elif run_state == "error":
            state = "error"
        elif run_state == "stopping":
            state = "stopped"

        service = {
            "state": state,
            "owned": owned,
            "pid": proc.pid if proc_alive else None,
            "port": port,
            "host": host,
            "web_port": web_port,
            "base_url": base,
            "web_url": f"http://127.0.0.1:{web_port}" if web_port else base,
            "uptime_s": int(max(0, now_ts() - started_at)) if (proc_alive and started_at) else (status_res or {}).get("uptime_s") if status_res else 0,
            "model": (health or {}).get("model") or (status_res or {}).get("model"),
            "loaded": bool((health or {}).get("loaded")),
            "loading": bool((health or {}).get("loading")),
            "percent": (health or {}).get("percent"),
            "swap": (health or {}).get("swap"),
            "exit_code": exit_code,
            "message": error_message if state == "error" else "",
            "detail": error_detail if state == "error" else "",
            "auth_error": auth_error,
            "config_path": cfg_path,
            "config_mode": info.get("mode"),
            "config_error": info.get("error", ""),
            "run_id": run_id,
            "log_file": log_file,
            "log_last_seq": last_seq,
            "recent_logs": recent,
        }

        # models
        raw_models = []
        if status_res and isinstance(status_res.get("models"), list):
            raw_models = status_res["models"]
        elif health and isinstance(health.get("models"), list):
            raw_models = health["models"]
        elif metrics_res and isinstance(metrics_res.get("models"), list):
            raw_models = metrics_res["models"]
        loaded_models = []
        if status_res and isinstance(status_res.get("loaded_models"), list):
            loaded_models = [str(x) for x in status_res["loaded_models"]]
        elif health and isinstance(health.get("loaded_models"), list):
            loaded_models = [str(x) for x in health["loaded_models"]]
        models = []
        for m in raw_models:
            if not isinstance(m, dict):
                continue
            st = m.get("status")
            if isinstance(st, dict):
                st = st.get("value")
            item = {
                "id": m.get("id") or m.get("model") or m.get("name"),
                "status": st or ("loaded" if m.get("loaded") else "unloaded"),
                "asleep": bool(m.get("asleep", False)),
                "context_length": m.get("context_length") or (m.get("meta") or {}).get("n_ctx"),
                "kv": m.get("kv"),
                "reasoning": m.get("reasoning"),
                "basalt": m.get("basalt"),
                "running": m.get("running", 0),
                "queued": m.get("queued", 0),
                "source": m.get("source"),
                "raw": m,
            }
            if not item["status"] and item["id"] in loaded_models:
                item["status"] = "loaded"
            models.append(item)
        # merge loaded_models not present in rows
        ids = {m["id"] for m in models}
        for lid in loaded_models:
            if lid not in ids:
                models.append({"id": lid, "status": "loaded", "asleep": False, "context_length": None,
                               "kv": None, "reasoning": None, "basalt": None, "running": 0, "queued": 0})

        # live metrics（含官方看板数据：预填充、排队、请求详情、专家分布、硬件曲线）
        live = {
            "tok_s": 0.0,
            "prefill_tok_s": 0.0,
            "prefill_tok_s_last": 0.0,
            "state": "offline",
            "phase": "",
            "generated": 0,
            "prompt_tokens": 0,
            "elapsed_s": 0.0,
            "load": None,
            "queued": 0,
            "preempted": 0,
            "queue": [],
            "slots": {"total": 0, "active": 0, "queue_depth": 0},
            "slot_table": [],
            "kv": {"used_tokens": 0, "capacity_tokens": None},
            "requests": [],
            "totals": {},
            "history": {"tok_s": [], "prefill_tok_s_mean": [], "gpus": []},
            "live_models": [],
            "conversation": {},
            "best": {},
            "queue_limits": None,
            "experts_map": {},
            "gaps": {},
            "engine": {},
            "hardware_static": {},
            "startup": {},
            "swap": {},
            "vram": {},
            "concurrency": {},
            "last_timings": {},
            "context": {},
        }
        if metrics_res:
            lv = metrics_res.get("live") or {}
            hist = metrics_res.get("history") or {}
            reqs = metrics_res.get("requests")
            reqs = reqs[:60] if isinstance(reqs, list) else []
            # 最近一次完成请求的预填充速度，用于「上次预填充」：
            # 全部命中缓存（reused >= prompt_tokens）或 prompt_ms 缺失的请求跳过，
            # 否则会用「整段 prompt_tokens ÷ 仅未命中部分的耗时」算出几十万 tok/s 的虚高值。
            last_pf = 0.0
            ordered = sorted([r for r in reqs if isinstance(r, dict)], key=lambda r: float(r.get("time") or 0), reverse=True)
            for r in ordered:
                pt = float(r.get("prompt_tokens") or 0)
                reused = float(r.get("reused") or 0)
                pms = float(r.get("prompt_ms") or 0)
                if pt <= 0 or pms <= 0:
                    continue
                fresh = pt - reused
                if reused > 0 and fresh <= 0:
                    continue
                tok = fresh if reused > 0 else pt
                if tok <= 0:
                    continue
                last_pf = tok / (pms / 1000.0)
                break
            live.update({
                "tok_s": lv.get("tok_s") or 0.0,
                "prefill_tok_s": lv.get("prefill_tok_s_mean") or 0.0,
                "prefill_tok_s_last": last_pf,
                "state": lv.get("state") or "idle",
                "phase": lv.get("phase") or "",
                "generated": lv.get("generated") or 0,
                "prompt_tokens": lv.get("prompt_tokens") or 0,
                "elapsed_s": lv.get("elapsed_s") or 0.0,
                "load": lv.get("load"),
                "queued": lv.get("queued") or 0,
                "preempted": lv.get("preempted") or 0,
                "queue": lv.get("queue") if isinstance(lv.get("queue"), list) else [],
                "slots": lv.get("slots") or live["slots"],
                "slot_table": metrics_res.get("slots") if isinstance(metrics_res.get("slots"), list) else [],
                "kv": lv.get("kv") or live["kv"],
                "requests": reqs,
                "totals": metrics_res.get("totals") or {},
                "history": {
                    "tok_s": (hist.get("tok_s") or [])[-60:],
                    "prefill_tok_s_mean": (hist.get("prefill_tok_s_mean") or [])[-60:],
                    "gpus": hist.get("gpus") or [],
                },
                "live_models": lv.get("models") or [],
                "conversation": metrics_res.get("conversation") or {},
                "best": metrics_res.get("best") or {},
                "queue_limits": metrics_res.get("queue_limits"),
                "experts_map": metrics_res.get("experts_map") or {},
                "gaps": metrics_res.get("gaps") or {},
                "engine": metrics_res.get("engine") or {},
                "hardware_static": metrics_res.get("hardware_static") or {},
                "startup": metrics_res.get("startup") or {},
                "swap": metrics_res.get("swap") or {},
            })
        elif health:
            live["state"] = "loading" if health.get("loading") else ("ready" if health.get("loaded") else "idle")
            live["slots"] = {"total": 1, "active": 0, "queue_depth": 0}
        if status_res:
            live["vram"] = status_res.get("vram") or {}
            live["concurrency"] = status_res.get("concurrency") or {}
            live["last_timings"] = status_res.get("last_timings") or {}
            live["context"] = status_res.get("context") or {}
            if not live["engine"] and isinstance(status_res.get("engine"), dict):
                live["engine"] = status_res["engine"]

        # hardware
        hardware = {"gpus": [], "ram": {"total_mib": 0, "used_mib": 0, "available_mib": 0}, "source": "nvidia-smi"}
        if status_res and isinstance(status_res.get("machine"), dict):
            mach = status_res["machine"]
            g = mach.get("gpu") or {}
            r = mach.get("ram") or {}
            if g:
                hardware["gpus"] = [{
                    "index": 0, "name": g.get("name") or "GPU",
                    "mem_used_mib": round(float(g.get("used_mib") or 0)),
                    "mem_total_mib": round(float(g.get("total_mib") or 0)),
                    "util_pct": round(float(g.get("util_pct") or 0)),
                    "temp_c": round(float(g.get("temp_c") or 0)),
                    "power_w": round(float(g.get("power_w") or 0), 1),
                    "power_limit_w": 0,
                }]
            if r:
                total = round(float(r.get("total_gib") or 0) * 1024)
                used = round(float(r.get("used_gib") or 0) * 1024)
                hardware["ram"] = {"total_mib": total, "used_mib": used, "available_mib": max(0, total - used)}
            hardware["source"] = "basalt"
        if metrics_res and isinstance(metrics_res.get("hardware"), dict):
            hw = metrics_res["hardware"]
            hw_gpus = hw.get("gpus") or []
            hw_static = (metrics_res.get("hardware_static") or {}).get("gpus") or []
            merged = []
            for i, hg in enumerate(hw_gpus):
                name = (hw_static[i].get("name") if i < len(hw_static) else None) or (
                    hardware["gpus"][i]["name"] if i < len(hardware["gpus"]) else "GPU")
                merged.append({
                    "index": hg.get("index", i),
                    "name": name,
                    "mem_used_mib": round(float(hg.get("mem_used") or 0) / 1048576.0),
                    "mem_total_mib": round(float(hg.get("mem_total") or 0) / 1048576.0),
                    "util_pct": round(float(hg.get("util") or 0)),
                    "temp_c": round(float(hg.get("temp") or 0)),
                    "power_w": round(float(hg.get("power") or 0), 1),
                    "power_limit_w": round(float(hg.get("power_limit") or 0), 1),
                })
            if merged:
                hardware["gpus"] = merged
            if hw.get("ram_total") and hw.get("ram_used"):
                total = round(float(hw["ram_total"]) / 1048576.0)
                used = round(float(hw["ram_used"]) / 1048576.0)
                hardware["ram"] = {"total_mib": total, "used_mib": used, "available_mib": max(0, total - used)}
            hardware["cpu_pct"] = hw.get("cpu")
            hardware["source"] = "basalt"
        if not hardware["gpus"]:
            hardware["gpus"] = self._smi()
            ram = system_ram_mib()
            hardware["ram"] = ram
        elif not hardware["ram"].get("total_mib"):
            hardware["ram"] = system_ram_mib()

        if state == "stopped" and not health and not proc_alive:
            for g in hardware["gpus"]:
                try:
                    self._gpu_baseline[str(g.get("index", 0))] = int(g.get("mem_used_mib") or 0)
                except Exception:
                    pass

        return {
            "service": service,
            "models": models,
            "live": live,
            "hardware": hardware,
            "config": {"mode": info.get("mode"), "path": cfg_path, "host": host, "port": port,
                       "web_port": web_port, "error": info.get("error", "")},
            "server_time": now_ts(),
        }

    # ------------------------------ controls -------------------------------
    def control(self, action: str, model=None) -> dict:
        action = (action or "").strip().lower()
        mapping = {
            "load": ("/v1/load", True),
            "unload": ("/v1/unload", True),
            "sleep": ("/sleep", False),
            "wake": ("/wake", False),
            "cache_clear": ("/v1/cache/clear", False),
        }
        if action not in mapping:
            return {"ok": False, "message": "不支持的操作"}
        path, need_model = mapping[action]
        if need_model and not model:
            return {"ok": False, "message": "缺少模型名称"}
        body = {}
        if model:
            body["model"] = model
        r = self._http_json(path, "POST", body, timeout=20)
        if r.get("ok"):
            labels = {"load": "加载", "unload": "卸载", "sleep": "休眠", "wake": "唤醒", "cache_clear": "清理会话缓存"}
            self._add_log(f"已执行操作：{labels.get(action, action)} {model or ''}".strip(), "info", "deck")
            return {"ok": True, "message": f"{labels.get(action, action)}指令已完成", "data": r.get("json")}
        js = r.get("json") if isinstance(r.get("json"), dict) else {}
        msg = ""
        if isinstance(js.get("error"), dict):
            msg = js["error"].get("message") or js["error"].get("type") or ""
        if not msg:
            msg = js.get("reason") or js.get("message") or r.get("text") or r.get("error") or "操作失败"
        low = str(msg).lower()
        if "cannot sleep" in low or "unsupported" in low:
            msg = "当前引擎/模型不支持休眠（Windows 上不可用），可以直接卸载来释放显存。"
        elif "no conversation cache" in low:
            msg = "当前没有已缓存的会话，无需清理。"
        elif r.get("status") == 409:
            msg = "模型正忙，稍后再试，或等当前请求结束后再操作。"
        elif r.get("status") == 404:
            msg = "没有找到这个模型，请确认模型已加载或别名正确。"
        elif r.get("status") == 503:
            msg = "模型暂时不可用：" + str(msg)
        return {"ok": False, "message": msg, "status": r.get("status"), "raw": js or r.get("text")}

    def chat_upstream(self, payload: dict):
        base = self.base_url()
        base_port = int(urllib.parse.urlparse(base).port or 80)
        if not self._port_open(base_port, timeout=0.4):
            return None, 503, {"error": {"message": "Basalt 服务还没有启动。请先在总览页点击「启动服务」，等模型就绪后再来对话。"}}
        body = {
            "model": payload.get("model"),
            "messages": payload.get("messages") or [],
            "stream": bool(payload.get("stream", True)),
        }
        if payload.get("max_tokens"):
            try:
                body["max_tokens"] = int(payload["max_tokens"])
            except Exception:
                pass
        if payload.get("temperature") is not None:
            try:
                body["temperature"] = float(payload["temperature"])
            except Exception:
                pass
        if payload.get("top_p") is not None:
            try:
                body["top_p"] = float(payload["top_p"])
            except Exception:
                pass
        eff = payload.get("reasoning_effort")
        if eff and eff not in ("default", "auto"):
            body["reasoning_effort"] = eff
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        headers = self._headers()
        headers["Accept"] = "text/event-stream" if body["stream"] else "application/json"
        req = urllib.request.Request(base + "/v1/chat/completions", data=data, headers=headers, method="POST")
        try:
            resp = urllib.request.urlopen(req, timeout=600)
            return resp, 200, None
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                js = json.loads(raw.decode("utf-8", errors="replace"))
            except Exception:
                js = {"error": {"message": raw.decode("utf-8", errors="replace")[:600] or f"HTTP {e.code}"}}
            return None, e.code, js
        except Exception as e:
            return None, 502, {"error": {"message": f"连接 Basalt 服务失败：{e}"}}

    # ------------------------------ misc -----------------------------------
    def open_target(self, target: str) -> dict:
        target = (target or "").strip().lower()
        if target == "install":
            path = Path(self.install["dir"]) if self.install else None
        elif target == "models":
            path = Path(self.model_dirs[0]) if self.model_dirs else None
        elif target == "logs":
            path = self.log_dir
        elif target == "data":
            path = self.data_dir
        elif target == "config":
            path = self.data_dir
        else:
            path = None
        if target in ("console", "official", "web"):
            st = self.status()
            if st["service"]["state"] in ("stopped", "error"):
                return {"ok": False, "message": "服务还没有启动，启动后再打开官方看板。"}
            url = st["service"]["web_url"]
            try:
                webbrowser.open(url)
            except Exception:
                pass
            return {"ok": True, "message": url}
        if target in ("repo", "github", "releases"):
            url = f"https://github.com/{REPO_APP}" + ("/releases" if target == "releases" else "")
            try:
                webbrowser.open(url)
            except Exception:
                pass
            return {"ok": True, "message": url}
        if not path or not Path(path).exists():
            return {"ok": False, "message": "目录还不存在"}
        try:
            if IS_WIN:
                os.startfile(str(path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
            return {"ok": True, "message": str(path)}
        except Exception as e:
            return {"ok": False, "message": f"无法打开目录：{e}"}

    # ------------------------------ updates --------------------------------
    def monitor(self) -> dict:
        """Official /api/monitor request log (usage, timings, in-flight)."""
        base = self.base_url()
        r = self._http_json("/api/monitor", "GET", None, 2.2, base)
        if not r.get("ok") or not isinstance(r.get("json"), dict):
            return {"ok": False, "requests": [], "in_flight": 0, "capacity": 0,
                    "error": r.get("error") or r.get("text") or "无法读取请求记录"}
        js = r["json"]
        reqs = js.get("requests") if isinstance(js.get("requests"), list) else []
        return {"ok": True, "requests": reqs[:400], "in_flight": js.get("in_flight") or 0,
                "capacity": js.get("capacity") or 0, "error": ""}

    def _mirror_order(self):
        sel = str(self.settings.get("update_mirror") or "auto").strip().lower()
        custom = str(self.settings.get("update_custom_mirror") or "").strip()
        if sel in ("auto", ""):
            return list(UPDATE_MIRRORS)
        if sel == "custom" and custom.startswith("http"):
            pref = custom.rstrip("/") + "/"
            return [{"id": "custom", "name": "自定义镜像", "prefix": pref}] + list(UPDATE_MIRRORS)
        if sel.startswith("http"):
            return [{"id": "custom", "name": "自定义镜像", "prefix": sel.rstrip("/") + "/"}] + list(UPDATE_MIRRORS)
        m = next((x for x in UPDATE_MIRRORS if x["id"] == sel), None)
        if m:
            return [m] + [x for x in UPDATE_MIRRORS if x["id"] != sel]
        return list(UPDATE_MIRRORS)

    def _fetch_url(self, url, timeout=8, api=False, max_bytes=4 * 1024 * 1024):
        headers = {"User-Agent": f"BasaltDeck/{APP_VERSION}",
                   "Accept": "application/vnd.github+json" if api else "*/*"}
        errors = []
        for m in self._mirror_order():
            prefix = m.get("prefix") or ""
            cand = (prefix + url) if prefix else url
            try:
                req = urllib.request.Request(cand, headers=headers)
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    data = r.read(max_bytes)
                return data, m.get("id"), m.get("name"), ""
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None, m.get("id"), m.get("name"), "还没有发布 Release"
                errors.append(f"{m.get('name')}: HTTP {e.code}")
            except Exception as e:
                errors.append(f"{m.get('name')}: {e}")
        return None, "", "", "；".join(errors[:3]) or "网络不可用"

    def _latest_release(self, repo, timeout=7):
        url = f"{GITHUB_API}/repos/{repo}/releases/latest"
        raw, mid, mname, err = self._fetch_url(url, timeout=timeout, api=True)
        if raw is None:
            return None, mid, mname, err
        try:
            data = json.loads(raw.decode("utf-8", errors="replace"))
        except Exception as e:
            return None, mid, mname, f"返回不是 JSON：{e}"
        tag = str(data.get("tag_name") or "").lstrip("vV")
        return {
            "tag": tag,
            "version": tag,
            "name": data.get("name") or data.get("tag_name") or tag,
            "url": data.get("html_url") or f"https://github.com/{repo}/releases",
            "published_at": data.get("published_at") or "",
            "notes": (data.get("body") or "")[:2400],
            "assets": [
                {"name": a.get("name") or "", "url": a.get("browser_download_url") or "", "size": int(a.get("size") or 0)}
                for a in (data.get("assets") or []) if isinstance(a, dict)
            ],
        }, mid, mname, ""

    def _download_file(self, url, dest, timeout=90, progress=None):
        last = ""
        for m in self._mirror_order():
            prefix = m.get("prefix") or ""
            cand = (prefix + url) if prefix else url
            try:
                req = urllib.request.Request(cand, headers={"User-Agent": f"BasaltDeck/{APP_VERSION}"})
                with urllib.request.urlopen(req, timeout=timeout) as r, open(dest, "wb") as f:
                    total = int(r.headers.get("Content-Length") or 0)
                    got = 0
                    while True:
                        chunk = r.read(64 * 1024)
                        if not chunk:
                            break
                        f.write(chunk)
                        got += len(chunk)
                        if progress and total:
                            progress(got, total)
                if Path(dest).stat().st_size > 0:
                    return m.get("id"), m.get("name"), ""
                last = f"{m.get('name')}: 下载内容为空"
            except Exception as e:
                last = f"{m.get('name')}: {e}"
            try:
                Path(dest).unlink(missing_ok=True)
            except Exception:
                pass
        return "", "", last or "网络不可用"

    def check_updates(self, force=False) -> dict:
        now = time.time()
        cached = self._updates_cache[1]
        if not force and cached and now - self._updates_cache[0] < 600:
            return cached
        installed = self.install["version"] if self.install else ""
        installed_v = tuple(self.install["version_tuple"]) if self.install else (0, 0, 0)
        app_v = parse_version(APP_VERSION)
        out = {
            "ok": False,
            "installed": installed, "latest": "", "has_update": False,
            "url": f"https://github.com/{REPO_ENGINE}/releases", "name": "", "published_at": "",
            "notes": "", "error": "", "mirror_used": "",
            "selected_mirror": str(self.settings.get("update_mirror") or "auto"),
            "mirrors": [{"id": m["id"], "name": m["name"], "prefix": m["prefix"]} for m in UPDATE_MIRRORS],
            "engine": {"installed": installed, "latest": "", "has_update": False,
                       "url": f"https://github.com/{REPO_ENGINE}/releases", "name": "",
                       "published_at": "", "notes": "", "error": ""},
            "app": {"installed": APP_VERSION, "latest": "", "has_update": False,
                    "url": f"https://github.com/{REPO_APP}/releases", "name": "",
                    "published_at": "", "notes": "", "asset_url": "", "asset_name": "",
                    "asset_size": 0, "error": "", "frozen": bool(getattr(sys, "frozen", False)),
                    "repo": REPO_APP},
            "progress": dict(self._update_progress),
        }
        # ---- Basalt 引擎更新
        rel, mid, mname, err = self._latest_release(REPO_ENGINE)
        if rel:
            lv = parse_version(rel["version"])
            upd = {"latest": rel["version"], "has_update": lv > installed_v, "url": rel["url"],
                   "name": rel["name"], "published_at": rel["published_at"], "notes": rel["notes"]}
            out["engine"].update(upd)
            out.update(upd)
            out["mirror_used"] = mid
        else:
            out["error"] = err or "无法获取 Basalt 版本信息"
            out["engine"]["error"] = out["error"]
        # ---- Basalt Deck 启动器自身更新
        rel2, mid2, mname2, err2 = self._latest_release(REPO_APP)
        app = out["app"]
        if rel2:
            av = parse_version(rel2["version"])
            app.update({"latest": rel2["version"], "has_update": av > app_v, "url": rel2["url"],
                        "name": rel2["name"], "published_at": rel2["published_at"], "notes": rel2["notes"]})
            assets = rel2.get("assets") or []
            pick = (next((a for a in assets if a["name"].lower().endswith(".exe")), None)
                    or next((a for a in assets if a["name"].lower().endswith(".zip") and "windows" in a["name"].lower()), None)
                    or next((a for a in assets if a["name"].lower().endswith(".zip")), None))
            if pick:
                app.update({"asset_url": pick["url"], "asset_name": pick["name"], "asset_size": pick["size"]})
            if not out["mirror_used"]:
                out["mirror_used"] = mid2
        else:
            app["error"] = err2 or "无法获取 Basalt Deck 版本信息"
            if not out["error"]:
                out["error"] = app["error"]
        out["ok"] = bool(rel or rel2)
        self._updates_cache = (now, out)
        return out

    def apply_update(self, kind="app") -> dict:
        kind = (kind or "app").strip().lower()
        if kind in ("deck", "launcher", "self", "app"):
            kind = "app"
        elif kind in ("engine", "basalt"):
            kind = "basalt"
        else:
            return {"ok": False, "message": "未知的更新类型"}
        self._update_progress = {"kind": kind, "state": "checking", "message": "正在检查最新版本…", "percent": 0, "path": ""}
        info = self.check_updates(force=True)
        if kind == "app":
            app = info.get("app") or {}
            if not app.get("latest"):
                self._update_progress.update({"state": "error", "message": app.get("error") or "无法获取最新版本"})
                return {"ok": False, "message": self._update_progress["message"]}
            if not app.get("has_update"):
                self._update_progress.update({"state": "done", "message": "已是最新版本", "percent": 100})
                return {"ok": False, "message": f"启动器已是最新版本 v{APP_VERSION}"}
            asset = app.get("asset_url")
            if not asset:
                self._update_progress.update({"state": "error", "message": "Release 暂无安装包"})
                return {"ok": False, "message": "最新 Release 还没有可下载的安装包（GitHub Actions 可能正在构建，稍后再试）",
                        "url": app.get("url")}
            upd_dir = self.data_dir / "updates"
            upd_dir.mkdir(parents=True, exist_ok=True)
            name = app.get("asset_name") or f"BasaltDeck-{app.get('latest')}.exe"
            dest = upd_dir / name
            self._update_progress = {"kind": "app", "state": "downloading",
                                     "message": f"正在下载 {name}…", "percent": 0, "path": str(dest)}

            def prog(got, total):
                self._update_progress["percent"] = int(got * 100 / total) if total else 0

            mid, mname, err = self._download_file(asset, dest, timeout=120, progress=prog)
            if not mid:
                self._update_progress.update({"state": "error", "message": err})
                return {"ok": False, "message": f"下载失败：{err}"}
            msg = f"已下载 v{app.get('latest')} 到 {dest}（来源：{mname}）"
            extra = ""
            if getattr(sys, "frozen", False) and name.lower().endswith(".exe") and IS_WIN:
                exe = Path(sys.executable)
                if exe.parent == self.base_dir:
                    try:
                        new_exe = exe.with_name(exe.name + ".new")
                        old_exe = exe.with_name(exe.name + ".old")
                        shutil.copy2(dest, new_exe)
                        try:
                            if old_exe.exists():
                                old_exe.unlink()
                        except Exception:
                            pass
                        os.replace(exe, old_exe)
                        try:
                            os.replace(new_exe, exe)
                        except Exception:
                            os.replace(old_exe, exe)
                            raise
                        extra = f"；新版本已就位（{exe}），关闭并重新打开 Basalt Deck 即生效"
                    except Exception as e:
                        extra = f"；自动替换失败（{e}），请手动把下载文件覆盖到 {exe}"
                else:
                    extra = f"；请手动把下载文件覆盖到 {exe}"
            elif not getattr(sys, "frozen", False):
                extra = "；当前是脚本模式运行，新版本文件已下载到 updates 目录"
            self._update_progress = {"kind": "app", "state": "done", "message": msg + extra, "percent": 100, "path": str(dest)}
            return {"ok": True, "message": msg + extra, "path": str(dest), "url": app.get("url"),
                    "latest": app.get("latest"), "progress": dict(self._update_progress)}
        # ---- Basalt 引擎
        eng = info.get("engine") or {}
        if not eng.get("latest"):
            self._update_progress.update({"state": "error", "message": eng.get("error") or "无法获取 Basalt 版本"})
            return {"ok": False, "message": self._update_progress["message"]}
        if not eng.get("has_update"):
            self._update_progress.update({"state": "done", "message": "已是最新版本", "percent": 100})
            return {"ok": False, "message": f"Basalt 已是最新版本 v{eng.get('installed') or '?'}"}
        rel, _, _, _ = self._latest_release(REPO_ENGINE)
        assets = (rel or {}).get("assets") or []
        upd_dir = self.data_dir / "updates" / f"basalt-{eng.get('latest')}"
        upd_dir.mkdir(parents=True, exist_ok=True)
        if not assets:
            tag = (rel or {}).get("tag") or ("v" + eng["latest"])
            assets = [{"name": f"basalt-{tag}.zip",
                       "url": f"https://github.com/{REPO_ENGINE}/archive/refs/tags/{tag}.zip", "size": 0}]
        saved, failed = [], []
        for i, a in enumerate(assets[:3]):
            if a.get("size") and a["size"] > 500 * 1024 * 1024:
                failed.append(f"{a['name']}（超过 500MB，请到 Release 页面手动下载）")
                continue
            dest = upd_dir / (a.get("name") or f"asset-{i}.bin")
            self._update_progress = {"kind": "basalt", "state": "downloading",
                                     "message": f"正在下载 {dest.name}…", "percent": 0, "path": str(dest)}

            def prog2(got, total):
                self._update_progress["percent"] = int(got * 100 / total) if total else 0

            mid, mname, err = self._download_file(a["url"], dest, timeout=180, progress=prog2)
            if mid:
                saved.append(str(dest))
            else:
                failed.append(f"{dest.name}: {err}")
        if not saved:
            msg = "下载失败：" + ("；".join(failed) or "网络不可用")
            self._update_progress.update({"state": "error", "message": msg})
            return {"ok": False, "message": msg, "url": eng.get("url")}
        msg = f"Basalt v{eng['latest']} 已下载到 {upd_dir}（{len(saved)} 个文件）。解压后覆盖到引擎目录（如 D:\\Basalt）即可完成升级；当前正在运行的服务不会被打断。"
        if failed:
            msg += " 部分文件失败：" + "；".join(failed)
        self._update_progress = {"kind": "basalt", "state": "done", "message": msg, "percent": 100, "path": str(upd_dir)}
        return {"ok": True, "message": msg, "path": str(upd_dir), "files": saved, "url": eng.get("url"),
                "latest": eng["latest"], "progress": dict(self._update_progress)}

    def set_api_key(self, action: str) -> dict:
        action = (action or "").strip().lower()
        if action == "generate":
            import secrets
            key = "bd-" + secrets.token_urlsafe(24)
            self.settings["api_key"] = key
            self.save_settings()
            return {"ok": True, "has_key": True, "api_key_masked": key[:6] + "…" + key[-4:]}
        if action == "clear":
            self.settings["api_key"] = ""
            self.save_settings()
            try:
                self.api_key_path.unlink(missing_ok=True)
            except Exception:
                pass
            return {"ok": True, "has_key": False, "api_key_masked": ""}
        return {"ok": False, "message": "未知操作"}

    def bootstrap(self) -> dict:
        with self.lock:
            draft = self.draft
            preflight = self.preflight
        info = self.config_info()
        return {
            "app": {"name": APP_NAME, "id": APP_ID, "version": APP_VERSION, "web_port": self.web_port,
                    "repo": REPO_APP, "engine_repo": REPO_ENGINE,
                    "releases_url": f"https://github.com/{REPO_APP}/releases",
                    "frozen": bool(getattr(sys, "frozen", False)),
                    "exe": sys.executable if getattr(sys, "frozen", False) else ""},
            "mirrors": UPDATE_MIRRORS,
            "vram_reserve_min_mib": VRAM_RESERVE_MIN_MIB,
            "ram_reserve_default_mib": RAM_RESERVE_DEFAULT_MIB,
            "install": self.install,
            "installs": self.installs,
            "caps": self.capabilities(),
            "models": self.models,
            "model_dirs": self.model_dirs,
            "settings": self.public_settings(),
            "draft": draft,
            "presets": PRESETS,
            "recommended": RECOMMENDED_MODELS,
            "preflight": preflight,
            "config": info,
            "paths": {
                "base_dir": str(self.base_dir),
                "data_dir": str(self.data_dir),
                "log_dir": str(self.log_dir),
                "managed_config": str(self.managed_config_path),
                "web_dir": str(self.web_dir),
            },
        }
