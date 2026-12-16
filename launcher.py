"""Basalt Deck 桌面启动器（PyInstaller 打包入口）。

职责：
  1. 在当前进程内启动本地 Deck 后端（127.0.0.1:8765，daemon 线程）；若端口已被另一个 Deck 实例占用则直接复用；
  2. 打开 Qt 原生桌面窗口（desktop/deck_app.py），窗口退出后进程一并结束。

未打包（源码运行）时也可以直接 `python launcher.py` 启动，效果与 exe 一致。
"""
import os
import sys
import threading
import time
import traceback

FROZEN = bool(getattr(sys, "frozen", False))
HERE = os.path.dirname(os.path.abspath(__file__))
MEI = getattr(sys, "_MEIPASS", "") if FROZEN else ""

if FROZEN:
    BASE = os.path.dirname(os.path.abspath(sys.executable))
    _paths = [MEI, os.path.join(MEI, "desktop")]
else:
    BASE = HERE
    _paths = [HERE, os.path.join(HERE, "desktop")]
for _p in _paths:
    if _p and os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

PORT = int(os.environ.get("BASALT_DECK_PORT", "8765") or "8765")


def _ensure_assets():
    """源码运行且缺少二进制图标时，从随仓库的 .b64 文本还原。"""
    import base64
    pairs = [
        (os.path.join(BASE, "web", "favicon.ico"), os.path.join(BASE, "web", "favicon.ico.b64")),
        (os.path.join(BASE, "desktop", "assets", "check.png"), os.path.join(BASE, "desktop", "assets", "check.png.b64")),
    ]
    for dst, src in pairs:
        if os.path.exists(dst) or not os.path.exists(src):
            continue
        try:
            with open(src, "r", encoding="ascii") as f:
                data = base64.b64decode(f.read().strip())
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(data)
        except Exception:
            pass


def _probe_ping():
    import json
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/ping", timeout=0.9) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def _shutdown_existing():
    """Ask the Deck backend on PORT to exit (keeps any running model service alive)."""
    import urllib.request
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/api/shutdown", data=b'{"stop_service": false}',
                                     headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=5).read()
    except Exception:
        pass


def _start_backend():
    """在后台线程里启动 Deck 本地 HTTP 服务；端口被同版本实例占用时复用，被旧版本占用则接管。"""
    import server  # noqa: WPS433  (延迟导入，确保 sys.path 已就绪)

    want = getattr(server, "APP_VERSION", "")
    httpd = None
    try:
        httpd, _core = server.create_server(port=PORT, host="127.0.0.1", base_dir=BASE)
    except OSError:
        info = _probe_ping()
        got = str((info or {}).get("version") or "")
        if info and want and got and got != want:
            # 端口上是旧版本后端（比如升级 exe 后旧进程还在跑）：让它退出后由新版本接管，
            # 否则旧后端不认识新字段/新参数（例如 start_model），选了模型也会被切回第一个。
            print(f"[launcher] replacing older backend {got} -> {want}", flush=True)
            _shutdown_existing()
            deadline = time.time() + 7.0
            while time.time() < deadline:
                time.sleep(0.25)
                try:
                    httpd, _core = server.create_server(port=PORT, host="127.0.0.1", base_dir=BASE)
                    break
                except OSError:
                    continue
        if httpd is None:
            # 已有同版本实例在监听该端口：直接复用，不再重复启动
            return None
    t = threading.Thread(target=httpd.serve_forever, name="deck-http", daemon=True)
    t.start()
    return httpd


def _wait_ready(timeout=8.0):
    import urllib.request
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/ping", timeout=0.8) as r:
                if b"basalt-deck" in r.read():
                    return True
        except Exception:
            pass
        time.sleep(0.15)
    return False


def main():
    if FROZEN:
        try:
            import multiprocessing
            multiprocessing.freeze_support()
        except Exception:
            pass

    httpd = None
    _ensure_assets()
    try:
        httpd = _start_backend()
    except Exception:
        traceback.print_exc()
    _wait_ready()

    import deck_app
    try:
        deck_app.main()
    finally:
        if httpd is not None:
            try:
                httpd.shutdown()
            except Exception:
                pass


if __name__ == "__main__":
    main()
