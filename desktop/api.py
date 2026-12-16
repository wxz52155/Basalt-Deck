"""Backend bridge for the desktop app: talks to the same local Deck server (127.0.0.1:8765)."""
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal

FROZEN = bool(getattr(sys, "frozen", False))
BASE = Path(sys.executable).resolve().parent if FROZEN else Path(__file__).resolve().parent.parent
PORT = 8765
URL = f"http://127.0.0.1:{PORT}"


# --------------------------------------------------------------------------- HTTP
def http_json(method, path, body=None, timeout=8):
    data = None
    headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(URL + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return json.loads(raw.decode("utf-8", "replace")) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            j = json.loads(raw.decode("utf-8", "replace"))
        except Exception:
            j = {"ok": False, "message": raw.decode("utf-8", "replace")[:300]}
        if not isinstance(j, dict):
            j = {"ok": False, "message": str(j)[:300]}
        j.setdefault("ok", False)
        return j
    except Exception as e:  # network error / timeout
        return {"ok": False, "message": str(e), "network": True}


def ping(timeout=0.9):
    try:
        with urllib.request.urlopen(URL + "/api/ping", timeout=timeout) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
            return d if d.get("app") == "basalt-deck" else None
    except Exception:
        return None


def _expected_version():
    """Version of the local source tree (core.py APP_VERSION)."""
    try:
        import re
        txt = (BASE / "core.py").read_text(encoding="utf-8", errors="replace")
        m = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', txt)
        if m:
            return m.group(1)
    except Exception:
        pass
    return ""


def _shutdown_old_backend():
    try:
        req = urllib.request.Request(URL + "/api/shutdown", data=b'{"stop_service": false}',
                                     headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=5).read()
    except Exception:
        pass


def _wait_ping(timeout, want=""):
    t0 = time.time()
    while time.time() - t0 < timeout:
        info = ping(0.6)
        if info and (not want or not info.get("version") or str(info.get("version")) == want):
            return True
        time.sleep(0.3)
    return False


def ensure_backend(timeout=25.0):
    """Make sure the local Deck backend is up; start it detached (pythonw) when absent.

    If an older-version backend is holding the port, ask it to exit and take over,
    otherwise old code would silently drop new draft fields (e.g. start_model).
    """
    want = _expected_version()
    info = ping()
    if info:
        got = str(info.get("version") or "")
        if not want or not got or got == want:
            return True
        _shutdown_old_backend()
        t0 = time.time()
        while time.time() - t0 < 6.5 and ping(0.4):
            time.sleep(0.25)
        if FROZEN:
            return _wait_ping(timeout, want)
    if FROZEN:
        # 打包后的 exe 由 launcher.py 在进程内启动后端，这里只等它就绪
        return _wait_ping(timeout, want)
    exe = BASE / "desktop" / "runtime" / "Scripts" / "pythonw.exe"
    if not exe.exists():
        exe = Path(sys.executable)
    flags = 0
    if os.name == "nt":
        flags = (getattr(subprocess, "CREATE_NO_WINDOW", 0)
                 | getattr(subprocess, "DETACHED_PROCESS", 0)
                 | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    try:
        subprocess.Popen(
            [str(exe), str(BASE / "server.py"), "--port", str(PORT), "--no-browser"],
            cwd=str(BASE), creationflags=flags,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True,
        )
    except Exception:
        pass
    return _wait_ping(timeout, want)


# --------------------------------------------------------------------------- background helpers
class Poller(QThread):
    """Polls /api/status (and /api/logs when asked) and emits dicts on the main thread."""
    status = Signal(dict)
    logs = Signal(dict)
    backend_down = Signal()

    def __init__(self, interval=1.5):
        super().__init__()
        self.interval = interval
        self.want_logs = False
        self._stop_evt = threading.Event()
        self._log_seq = None

    def stop(self):
        self._stop_evt.set()

    def reset_logs(self):
        self._log_seq = None

    def run(self):
        down = False
        while not self._stop_evt.is_set():
            t0 = time.time()
            st = http_json("GET", "/api/status", timeout=4)
            if st.get("network"):
                if not down:
                    down = True
                    self.backend_down.emit()
            else:
                down = False
                self.status.emit(st)
                if self.want_logs:
                    q = "" if self._log_seq is None else f"?after={self._log_seq}"
                    lg = http_json("GET", "/api/logs" + q, timeout=4)
                    if not lg.get("network"):
                        lines = lg.get("lines") or []
                        if lines or self._log_seq is None:
                            self._log_seq = lg.get("last_seq", self._log_seq)
                            self.logs.emit(lg)
            elapsed = time.time() - t0
            self._stop_evt.wait(max(0.25, self.interval - elapsed))


_keep = set()


class _Bridge(QObject):
    done = Signal(object)
    fail = Signal(str)


def run_async(fn, on_done=None, on_fail=None):
    """Run fn() in a daemon thread; callbacks fire on the Qt main thread."""
    br = _Bridge()
    _keep.add(br)

    def _cleanup(*_):
        _keep.discard(br)

    if on_done:
        br.done.connect(on_done)
    if on_fail:
        br.fail.connect(on_fail)
    br.done.connect(_cleanup)
    br.fail.connect(_cleanup)

    def work():
        try:
            res = fn()
        except Exception as e:  # noqa: BLE001
            try:
                br.fail.emit(str(e))
            except RuntimeError:
                pass
            return
        try:
            br.done.emit(res)
        except RuntimeError:
            pass

    threading.Thread(target=work, daemon=True).start()
    return br


class ChatWorker(QThread):
    """Streams a chat completion through /api/chat (SSE) and emits deltas."""
    chunk = Signal(str, str)     # reasoning_delta, content_delta
    usage = Signal(dict)         # {"usage":..., "timings":...}
    failed = Signal(str)
    done = Signal()

    def __init__(self, payload):
        super().__init__()
        self.payload = payload
        self._cancel = threading.Event()
        self._resp = None
        self.stopped = False

    def cancel(self):
        self.stopped = True
        self._cancel.set()
        try:
            if self._resp is not None:
                self._resp.close()
        except Exception:
            pass

    def _err_msg(self, raw):
        try:
            j = json.loads(raw)
            err = j.get("error")
            if isinstance(err, dict):
                return err.get("message") or err.get("type") or "请求失败"
            return j.get("message") or raw[:300]
        except Exception:
            return raw[:300] or "请求失败"

    def run(self):
        stream = bool(self.payload.get("stream", True))
        body = json.dumps(self.payload).encode("utf-8")
        req = urllib.request.Request(URL + "/api/chat", data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            resp = urllib.request.urlopen(req, timeout=900)
            self._resp = resp
        except urllib.error.HTTPError as e:
            self.failed.emit(self._err_msg(e.read().decode("utf-8", "replace")))
            return
        except Exception as e:
            if not self._cancel.is_set():
                self.failed.emit(f"请求失败：{e}")
            return
        try:
            if not stream:
                raw = resp.read().decode("utf-8", "replace")
                j = json.loads(raw)
                if isinstance(j, dict) and j.get("error"):
                    self.failed.emit(self._err_msg(raw))
                    return
                msg = ((j.get("choices") or [{}])[0].get("message") or {}) if isinstance(j, dict) else {}
                self.chunk.emit(msg.get("reasoning_content") or "", msg.get("content") or "")
                self.usage.emit({"usage": j.get("usage"), "timings": j.get("timings")})
                self.done.emit()
                return
            usage, timings = None, None
            buf = b""
            while not self._cancel.is_set():
                line = resp.readline()
                if not line:
                    break
                try:
                    text = line.decode("utf-8", "replace").strip()
                except Exception:
                    continue
                if not text.startswith("data:"):
                    continue
                ds = text[5:].strip()
                if not ds or ds == "[DONE]":
                    continue
                try:
                    j = json.loads(ds)
                except Exception:
                    continue
                if j.get("usage"):
                    usage = j.get("usage")
                if j.get("timings"):
                    timings = j.get("timings")
                ch = (j.get("choices") or [None])[0] or {}
                d = ch.get("delta") or {}
                rc = d.get("reasoning_content") or ""
                ct = d.get("content") or ""
                if rc or ct:
                    self.chunk.emit(rc, ct)
            if self._cancel.is_set():
                return
            self.usage.emit({"usage": usage, "timings": timings})
            self.done.emit()
        except Exception as e:
            if not self._cancel.is_set():
                self.failed.emit(f"读取回复失败：{e}")
        finally:
            try:
                resp.close()
            except Exception:
                pass


# --------------------------------------------------------------------------- derived state
STATE_META = {
    "stopped": {"label": "服务未启动", "sub": "模型还没加载，点一下「启动服务」就能开聊。", "tone": "idle", "icon": "power"},
    "starting": {"label": "正在启动", "sub": "正在准备引擎进程…", "tone": "warn", "icon": "power"},
    "loading": {"label": "正在加载模型", "sub": "正在把权重搬进显存和内存，请稍候…", "tone": "warn", "icon": "power"},
    "ready": {"label": "服务已就绪", "sub": "模型已加载，随时可以对话或接入客户端。", "tone": "ok", "icon": "zap"},
    "external": {"label": "外部服务运行中", "sub": "这个服务不是 Deck 启动的，只监控不接管。", "tone": "ok", "icon": "wifi"},
    "stopping": {"label": "正在停止", "sub": "正在释放显存和内存…", "tone": "warn", "icon": "power"},
    "error": {"label": "启动失败", "sub": "Basalt 没有成功启动，展开服务日志可以看到完整输出。", "tone": "danger", "icon": "alert-triangle"},
}


def fmt_num(n):
    try:
        n = float(n)
    except Exception:
        return "—"
    if abs(n - round(n)) < 1e-9:
        return f"{int(round(n)):,}"
    return f"{n:,.1f}"


def fmt_gb_mib(mib):
    try:
        mib = float(mib or 0)
    except Exception:
        return "—"
    return f"{mib / 1024:.1f} GB"


def fmt_gb_bytes(b):
    try:
        b = float(b or 0)
    except Exception:
        return "—"
    gb = b / (1024 ** 3)
    if gb >= 10:
        return f"{gb:.1f} GB"
    return f"{gb:.2f} GB"


def fmt_ctx(n):
    try:
        n = int(n or 0)
    except Exception:
        return "—"
    if n >= 1048576 and n % 1048576 == 0:
        return f"{n // 1048576}M"
    if n >= 1024:
        v = n / 1024
        return f"{v:.0f}K" if abs(v - round(v)) < 0.05 else f"{v:.1f}K"
    return str(n)


def fmt_duration(sec):
    try:
        sec = int(max(0, float(sec or 0)))
    except Exception:
        return "—"
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    if h:
        return f"{h} 小时 {m} 分"
    if m:
        return f"{m} 分 {s} 秒"
    return f"{s} 秒"


def fmt_ago(sec):
    try:
        s = max(0, int(round(float(sec or 0))))
    except Exception:
        return ""
    if s < 5:
        return "刚刚"
    if s < 60:
        return f"{s} 秒前"
    if s < 3600:
        return f"{round(s / 60)} 分钟前"
    if s < 86400:
        return f"{round(s / 3600)} 小时前"
    return f"{round(s / 86400)} 天前"


def fmt_clock(ts):
    try:
        return time.strftime("%H:%M:%S", time.localtime(float(ts)))
    except Exception:
        return "--:--:--"


def short_gpu(name):
    n = str(name or "GPU")
    for junk in ("NVIDIA ", "GeForce ", "AMD ", "Radeon "):
        n = n.replace(junk, "")
    return n


def compute_speed(status, memory=None):
    """Live / last / average / best decode speed, falling back to remembered values when offline."""
    st = status or {}
    svc = st.get("service") or {}
    live = st.get("live") or {}
    totals = live.get("totals") or {}
    reqs = live.get("requests") if isinstance(live.get("requests"), list) else []
    now = float(st.get("server_time") or time.time())
    live_tok = float(live.get("tok_s") or 0)
    online = svc.get("state") in ("ready", "external")
    generating = bool(online and live.get("state") == "generating" and live_tok > 0.05)
    last = None
    avg = None
    best = None
    count = 0
    last_req = next((r for r in reqs if r and float(r.get("decode_tok_s") or 0) > 0.01), None)
    if online and last_req:
        last = {
            "tok_s": float(last_req.get("decode_tok_s") or 0),
            "tokens": int(last_req.get("output_tokens") or 0),
            "ttft_s": float(last_req["ttft_s"]) if last_req.get("ttft_s") is not None else None,
            "prompt": int(last_req.get("prompt_tokens") or 0),
            "ago": max(0.0, now - float(last_req.get("time") or now)),
            "time": float(last_req.get("time") or 0),
        }
    if online:
        written = float(totals.get("written") or 0)
        decode_ms = float(totals.get("decode_ms") or 0)
        if written > 0 and decode_ms > 0:
            avg = written / (decode_ms / 1000.0)
        bd = ((live.get("best") or {}).get("decode") or {})
        if float(bd.get("tok_s") or 0) > 0:
            best = float(bd["tok_s"])
        count = int(totals.get("requests") or 0)
    from_memory = False
    if not last and isinstance(memory, dict) and memory.get("last"):
        last = dict(memory["last"])
        if avg is None:
            avg = memory.get("avg")
        if best is None:
            best = memory.get("best")
        if not count:
            count = int(memory.get("count") or 0)
        from_memory = True
    return {
        "live_tok": live_tok, "generating": generating, "last": last, "avg": avg, "best": best,
        "count": count, "from_memory": from_memory, "online": online, "state": live.get("state") or "offline",
    }


def chart_series(status, samples):
    """Live samples while/after generating this session, else the server's recent request speeds."""
    live = (status or {}).get("live") or {}
    vals = [float(s.get("tok") or 0) for s in (samples or [])]
    if any(v > 0.05 for v in vals):
        return {"vals": vals, "mode": "live"}
    reqs = [r for r in (live.get("requests") or []) if r and float(r.get("decode_tok_s") or 0) > 0.01]
    reqs = list(reversed(reqs[:40]))
    svc = (status or {}).get("service") or {}
    if svc.get("state") in ("ready", "external") and reqs:
        return {"vals": [float(r.get("decode_tok_s") or 0) for r in reqs], "mode": "history"}
    return {"vals": vals, "mode": "empty"}


def verdict_label(verdict):
    v = str(verdict or "").lower()
    if v in ("fits", "vram", "ok", "yes"):
        return "可以启动 · 全部装进显存"
    if v in ("ram", "hybrid", "partial"):
        return "可以启动 · 专家借用内存"
    if v in ("no", "fail", "insufficient"):
        return "放不下 · 需要调整"
    return "预检结果"


def verdict_tone(verdict):
    v = str(verdict or "").lower()
    if v in ("fits", "vram", "ok", "yes", "ram", "hybrid", "partial"):
        return "ok"
    if v in ("no", "fail", "insufficient"):
        return "danger"
    return "warn"


def friendly_why(why, mem=None):
    w = str(why or "").strip()
    if not w:
        return ""
    import re
    m = re.search(r"--max-context\s+(\d+)\s*:?\s*its KV leaves the main card's expert cache\s+(\d+)\s+slots,\s*a token needs\s+(\d+)", w)
    if m:
        ctx, slots, need = int(m.group(1)), int(m.group(2)), int(m.group(3))
        tip = f"上下文 {ctx:,} 太大：KV 缓存把主显卡的可用显存占满了，留给专家缓存的位置只剩 {slots} 个（每个 token 的 KV 要占 {need:,} 字节）。"
        if isinstance(mem, dict) and isinstance(mem.get("largest_context"), dict):
            cur = mem.get("kv") or ""
            row = mem["largest_context"].get(cur) or {}
            fit = int(row.get("starts") or 0)
            if 0 < fit < ctx:
                tip += f"当前 {cur} KV 下，能放下的最大上下文约为 {fit:,}。"
        return tip + "把上下文调小，或换用更省显存的 KV 类型（int8 / nvfp4 / k8v4）就能启动。"
    return w
