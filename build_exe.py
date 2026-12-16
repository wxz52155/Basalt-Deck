"""一键打包 Basalt Deck 桌面版（PyInstaller）。

用法：
    python build_exe.py              # 打包单文件 dist/BasaltDeck.exe（默认）
    python build_exe.py --onedir     # 打包文件夹 dist/BasaltDeck/（启动更快，体积更分散）
    python build_exe.py --no-clean   # 复用上次的 build 缓存，打包更快

脚本会自动寻找同时装有 PySide6 与 PyInstaller 的 Python：
  1) desktop/runtime（Setup-Desktop-Runtime.cmd 创建的运行时）
  2) 当前解释器（GitHub Actions 里就是系统 Python）

依赖安装：
    pip install pyinstaller "pyside6-essentials==6.8.*"
    # 或者本地运行时：
    uv pip install --python desktop/runtime/Scripts/python.exe pyinstaller
"""
import base64
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def ensure_assets() -> None:
    """仓库里图标以 .b64 文本保存（方便纯文本同步/PR），打包前还原成二进制。"""
    pairs = [
        (ROOT / "web" / "favicon.ico", ROOT / "web" / "favicon.ico.b64"),
        (ROOT / "desktop" / "assets" / "check.png", ROOT / "desktop" / "assets" / "check.png.b64"),
    ]
    for dst, src in pairs:
        if dst.exists() or not src.exists():
            continue
        try:
            data = base64.b64decode(src.read_text(encoding="ascii").strip())
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            print(f"[build] 已还原资源：{dst.relative_to(ROOT)}")
        except Exception as e:
            print(f"[build] 还原资源失败 {dst.name}: {e}")


def _runtime_py() -> Path:
    if os.name == "nt":
        return ROOT / "desktop" / "runtime" / "Scripts" / "python.exe"
    return ROOT / "desktop" / "runtime" / "bin" / "python"


def _has_build_env(py: Path) -> bool:
    try:
        r = subprocess.run([str(py), "-c", "import PySide6, PyInstaller"], capture_output=True, timeout=40)
        return r.returncode == 0
    except Exception:
        return False


DESKTOP_MODULES = [
    "server", "core", "deck_app", "api", "theme", "icons", "ui_kit",
    "page_dashboard", "page_models", "page_preflight", "page_chat",
    "page_monitor", "page_logs", "page_misc",
]


def _utf8_stdout():
    """GitHub Actions / 非 UTF-8 控制台下打印中文会 UnicodeEncodeError，统一强制 UTF-8。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def main(argv=None) -> int:
    _utf8_stdout()
    argv = list(sys.argv[1:] if argv is None else argv)
    onedir = "--onedir" in argv
    clean = "--no-clean" not in argv
    ensure_assets()

    py = None
    cands = []
    rp = _runtime_py()
    if rp.exists():
        cands.append(rp)
    cands.append(Path(sys.executable))
    for cand in cands:
        if _has_build_env(cand):
            py = cand
            break
    if py is None:
        print("[build] 找不到同时装有 PySide6 和 PyInstaller 的 Python。")
        print('        请先执行：pip install pyinstaller "pyside6-essentials==6.8.*"')
        print("        或本地：  uv pip install --python desktop/runtime/Scripts/python.exe pyinstaller")
        return 1

    icon = ROOT / "web" / "favicon.ico"
    cmd = [
        str(py), "-m", "PyInstaller",
        "--noconfirm",
        "--windowed",
        "--name", "BasaltDeck",
        "--distpath", str(ROOT / "dist"),
        "--workpath", str(ROOT / "build"),
        "--specpath", str(ROOT / "build"),
        "--paths", str(ROOT),
        "--paths", str(ROOT / "desktop"),
        "--add-data", f"{ROOT / 'web'}{os.pathsep}web",
        "--add-data", f"{ROOT / 'desktop' / 'assets'}{os.pathsep}desktop/assets",
    ]
    if clean:
        cmd.append("--clean")
    cmd.append("--onefile" if not onedir else "--onedir")
    if icon.exists():
        cmd += ["--icon", str(icon)]
    for m in DESKTOP_MODULES:
        cmd += ["--hidden-import", m]
    cmd.append(str(ROOT / "launcher.py"))

    print(f"[build] python  : {py}")
    print(f"[build] mode    : {'onedir' if onedir else 'onefile'}")
    print("[build] running PyInstaller ...")
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    r = subprocess.run(cmd, cwd=str(ROOT), env=env)
    if r.returncode != 0:
        print(f"[build] PyInstaller 失败（退出码 {r.returncode}）")
        return r.returncode

    exe = ROOT / "dist" / ("BasaltDeck/BasaltDeck.exe" if onedir else "BasaltDeck.exe")
    if exe.exists():
        size_mb = exe.stat().st_size / (1024 * 1024)
        print(f"[build] 完成：{exe}（{size_mb:.1f} MB）")
    else:
        print("[build] 未找到预期的输出文件，请检查上面的日志。")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
