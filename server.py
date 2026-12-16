# -*- coding: utf-8 -*-
"""Basalt Deck local web server (standard library only)."""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
import traceback
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core import APP_ID, APP_NAME, APP_VERSION, DeckCore, read_text_tail, write_json  # noqa: E402

CORE: DeckCore | None = None
SERVER_PORT = 8765


def log_error(text: str):
    try:
        d = BASE_DIR / "data" / "logs"
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "deck.log", "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {text}\n")
    except Exception:
        pass


class Handler(BaseHTTPRequestHandler):
    server_version = f"BasaltDeck/{APP_VERSION}"
    protocol_version = "HTTP/1.1"

    # ------------------------------ helpers -------------------------------
    def log_message(self, fmt, *args):  # silence default request logging
        return

    def _send(self, code: int, body: bytes, content_type: str, extra_headers=None):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send(code, body, "application/json; charset=utf-8")

    def send_error_json(self, message, code=400, **extra):
        payload = {"ok": False, "error": str(message), "message": str(message)}
        payload.update(extra)
        self.send_json(payload, code)

    def read_body(self, limit=8 * 1024 * 1024):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except Exception:
            n = 0
        if n <= 0:
            return {}
        if n > limit:
            raise ValueError("请求体过大")
        raw = self.rfile.read(n)
        if not raw:
            return {}
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception as e:
            raise ValueError(f"请求体不是有效的 JSON：{e}")

    def _query(self):
        u = urllib.parse.urlparse(self.path)
        return u.path, urllib.parse.parse_qs(u.query)

    # ------------------------------- GET -----------------------------------
    def do_GET(self):
        try:
            path, qs = self._query()
            if path == "/api/ping":
                return self.send_json({"ok": True, "app": APP_ID, "name": APP_NAME, "version": APP_VERSION,
                                       "pid": os.getpid(), "port": SERVER_PORT})
            if path == "/api/bootstrap":
                return self.send_json(CORE.bootstrap())
            if path == "/api/status":
                return self.send_json(CORE.status())
            if path == "/api/monitor":
                return self.send_json(CORE.monitor())
            if path == "/api/update/status":
                return self.send_json({"ok": True, "progress": dict(CORE._update_progress), "app_version": APP_VERSION})
            if path == "/api/logs":
                after = qs.get("after", [None])[0]
                return self.send_json(CORE.get_logs(after))
            if path == "/api/preflight":
                return self.send_json({"ok": True, "preflight": CORE.preflight})
            if path == "/api/doctor":
                return self._api_doctor()
            if path == "/api/config/preview":
                info = CORE.config_info()
                cfg = info.get("config")
                text = ""
                if info.get("mode") == "external" and Path(info.get("path", "")).exists():
                    text = read_text_tail(Path(info["path"]), 200000)
                elif cfg is not None:
                    text = json.dumps(cfg, ensure_ascii=False, indent=2)
                return self.send_json({"ok": True, "mode": info.get("mode"), "path": info.get("path"),
                                       "error": info.get("error", ""), "config": cfg, "text": text})
            if path == "/api/key":
                return self.send_json({"ok": True, "key": CORE.settings.get("api_key", "")})
            if path == "/api/updates":
                force = qs.get("force", ["0"])[0] in ("1", "true", "yes")
                return self.send_json(CORE.check_updates(force=force))
            if path.startswith("/api/"):
                return self.send_error_json("未知接口", 404)
            return self._serve_static(path)
        except BrokenPipeError:
            return
        except Exception as e:
            log_error("GET " + self.path + "\n" + traceback.format_exc())
            try:
                self.send_error_json(f"服务器内部错误：{e}", 500)
            except Exception:
                pass

    def _api_doctor(self):
        if not CORE.install:
            return self.send_json({"ok": False, "error": "未找到 Basalt 引擎", "checks": []})
        info = CORE.config_info()
        tmp = CORE.data_dir / "doctor_config.json"
        cfg = info.get("config")
        if isinstance(cfg, dict):
            write_json(tmp, cfg)
            cfg_path = str(tmp)
        else:
            cfg_path = info.get("path") if info.get("mode") == "external" and Path(info.get("path", "")).exists() else None
        model_dir = CORE.model_dirs[0] if CORE.model_dirs else None
        data = CORE.run_doctor(cfg_path, model_dir)
        data["ok"] = bool(data.get("ok"))
        return self.send_json(data)

    def _serve_static(self, path: str):
        files = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/index.html": ("index.html", "text/html; charset=utf-8"),
            "/app.css": ("app.css", "text/css; charset=utf-8"),
            "/app.js": ("app.js", "application/javascript; charset=utf-8"),
            "/favicon.svg": ("favicon.svg", "image/svg+xml"),
        }
        if path not in files:
            body = b"Not found"
            return self._send(404, body, "text/plain; charset=utf-8")
        name, ctype = files[path]
        f = CORE.web_dir / name
        if not f.exists():
            return self._send(404, f"{name} not built yet".encode("utf-8"), "text/plain; charset=utf-8")
        data = f.read_bytes()
        extra = {"Cache-Control": "no-cache, no-store, must-revalidate"}
        return self._send(200, data, ctype, extra)

    # ------------------------------- POST ----------------------------------
    def do_POST(self):
        self._handle_write("POST")

    def do_PUT(self):
        self._handle_write("PUT")

    def do_OPTIONS(self):
        self._send(204, b"", "text/plain")

    def _handle_write(self, method: str):
        try:
            path, _ = self._query()
            if path == "/api/chat":
                return self._api_chat()
            body = self.read_body()

            if path == "/api/settings":
                return self._api_settings(body)
            if path == "/api/draft":
                draft = body.get("draft") if isinstance(body, dict) and "draft" in body else body
                new_draft = CORE.update_draft(draft)
                return self.send_json({"ok": True, "draft": new_draft, "config": CORE.build_basalt_config(new_draft)})
            if path == "/api/refresh":
                CORE.refresh_catalog(save=True)
                return self.send_json({"ok": True, **CORE.bootstrap()})
            if path == "/api/preflight":
                try:
                    result = CORE.run_preflight(body if isinstance(body, dict) else {})
                    return self.send_json({"ok": True, "preflight": result})
                except ValueError as e:
                    return self.send_error_json(str(e), 400)
            if path == "/api/config/check":
                draft = body.get("draft") if isinstance(body, dict) else None
                cfg = CORE.build_basalt_config(draft if isinstance(draft, dict) else CORE.draft)
                tmp = CORE.data_dir / "config_check.json"
                write_json(tmp, cfg)
                res = CORE.run_config_check(tmp)
                return self.send_json({"ok": True, "result": res, "config": cfg})
            if path == "/api/config/import":
                try:
                    draft = CORE.import_external_config(str(body.get("path") or ""))
                    return self.send_json({"ok": True, "draft": draft, **CORE.bootstrap()})
                except ValueError as e:
                    return self.send_error_json(str(e), 400)
            if path == "/api/service/start":
                draft = body.get("draft") if isinstance(body, dict) else None
                model = body.get("model") if isinstance(body, dict) else None
                res = CORE.start_service(draft if isinstance(draft, dict) else None, model=model)
                return self.send_json(res, 200 if res.get("ok") else 409)
            if path == "/api/service/stop":
                res = CORE.stop_service(force_external=bool(body.get("force_external")))
                return self.send_json(res, 200 if res.get("ok") else 409)
            if path == "/api/service/restart":
                draft = body.get("draft") if isinstance(body, dict) else None
                model = body.get("model") if isinstance(body, dict) else None
                res = CORE.restart_service(draft if isinstance(draft, dict) else None, model=model)
                return self.send_json(res, 200 if res.get("ok") else 409)
            if path == "/api/control":
                res = CORE.control(body.get("action"), body.get("model"))
                return self.send_json(res, 200 if res.get("ok") else 409)
            if path == "/api/open":
                res = CORE.open_target(body.get("target"))
                return self.send_json(res, 200 if res.get("ok") else 400)
            if path == "/api/apikey":
                res = CORE.set_api_key(body.get("action"))
                return self.send_json(res, 200 if res.get("ok") else 400)
            if path == "/api/updates":
                return self.send_json(CORE.check_updates(force=bool(body.get("force", True))))
            if path == "/api/update/apply":
                res = CORE.apply_update(str(body.get("kind") or "app"))
                return self.send_json(res, 200 if res.get("ok") else 409)
            if path == "/api/shutdown":
                stop_svc = bool(body.get("stop_service", True))
                stopped = None
                if stop_svc:
                    st = CORE.status()
                    if st["service"]["state"] not in ("stopped", "error"):
                        if st["service"]["owned"]:
                            stopped = CORE.stop_service()
                        else:
                            stopped = {"ok": False, "message": "外部服务未停止"}
                self.send_json({"ok": True, "message": "Basalt Deck 已退出", "service": stopped})
                threading.Timer(0.6, lambda: os._exit(0)).start()
                return
            return self.send_error_json("未知接口", 404)
        except ValueError as e:
            return self.send_error_json(str(e), 400)
        except BrokenPipeError:
            return
        except ConnectionAbortedError:
            return
        except Exception as e:
            log_error(f"{method} {self.path}\n" + traceback.format_exc())
            try:
                self.send_error_json(f"服务器内部错误：{e}", 500)
            except Exception:
                pass

    def _api_settings(self, body):
        if not isinstance(body, dict):
            return self.send_error_json("无效的设置数据", 400)
        patch = body.get("settings") if isinstance(body.get("settings"), dict) else body
        s = CORE.settings
        if "install_dir" in patch:
            p = CORE._normalize_install_dir(patch.get("install_dir"))
            if p is not None:
                if not (p / "bin" / ("basalt.exe" if os.name == "nt" else "basalt")).exists():
                    return self.send_error_json(f"该目录下没有 bin\\basalt.exe：{p}", 400)
                s["install_dir"] = str(p)
        if "model_dirs" in patch and isinstance(patch.get("model_dirs"), list):
            dirs = []
            for d in patch["model_dirs"]:
                d = str(d or "").strip().strip('"')
                if d and Path(d).is_dir():
                    dirs.append(str(Path(d).resolve()))
            s["model_dirs"] = dirs
        for key in ("python_exe", "cuda_bin", "external_config", "theme", "update_mirror", "update_custom_mirror"):
            if key in patch:
                val = str(patch.get(key) or "").strip().strip('"')
                if key == "external_config" and val and not Path(val).exists():
                    return self.send_error_json(f"找不到配置文件：{val}", 400)
                if key == "theme" and val not in ("dark", "light", "system"):
                    val = "dark"
                if key == "update_mirror" and val not in ("", "auto", "custom", "direct", "gh-proxy", "ghfast", "moeyy", "gitmirror") and not val.startswith("http"):
                    val = "auto"
                s[key] = val
        CORE.save_settings()
        CORE.refresh_catalog(save=True)
        if CORE.install:
            s["install_dir"] = CORE.install["dir"]
            CORE.save_settings()
        return self.send_json({"ok": True, **CORE.bootstrap()})

    def _api_chat(self):
        try:
            payload = self.read_body(limit=6 * 1024 * 1024)
        except ValueError as e:
            return self.send_error_json(str(e), 400)
        if not isinstance(payload, dict):
            return self.send_error_json("无效的对话请求", 400)
        resp, code, err = CORE.chat_upstream(payload)
        if err is not None:
            return self.send_json(err, code)
        stream = bool(payload.get("stream", True))
        if stream:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache, no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            try:
                while True:
                    line = resp.readline()
                    if not line:
                        break
                    self.wfile.write(line)
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError, TimeoutError, OSError):
                pass
            finally:
                try:
                    resp.close()
                except Exception:
                    pass
            return
        try:
            raw = resp.read()
            try:
                data = json.loads(raw.decode("utf-8", errors="replace"))
            except Exception:
                data = {"error": {"message": raw.decode("utf-8", errors="replace")[:1000]}}
            self.send_json(data, 200)
        except Exception as e:
            self.send_error_json(f"读取模型回复失败：{e}", 502)
        finally:
            try:
                resp.close()
            except Exception:
                pass


class DeckHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows SO_REUSEADDR lets a second process steal a busy port, so only reuse on POSIX.
    allow_reuse_address = (os.name != "nt")


def _probe_existing(port: int, host: str = "127.0.0.1"):
    try:
        with urllib.request.urlopen(f"http://{host}:{port}/api/ping", timeout=1.2) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
            return data if data.get("app") == "basalt-deck" else None
    except Exception:
        return None


def create_server(port: int = 8765, host: str = "127.0.0.1", base_dir=None, web_dir=None):
    """Create the HTTP server + DeckCore. Returns (httpd, core). Raises OSError if port is busy."""
    global CORE, SERVER_PORT
    SERVER_PORT = port
    base = Path(base_dir).resolve() if base_dir else (Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else BASE_DIR)
    wdir = Path(web_dir).resolve() if web_dir else (Path(getattr(sys, "_MEIPASS", "")) / "web" if getattr(sys, "_MEIPASS", "") else None)
    httpd = DeckHTTPServer((host, port), Handler)
    CORE = DeckCore(base, web_port=port, web_dir=wdir)
    return httpd, CORE


def main():
    parser = argparse.ArgumentParser(description="Basalt Deck local server")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--base-dir", default="")
    parser.add_argument("--web-dir", default="")
    args = parser.parse_args()

    url = f"http://127.0.0.1:{args.port}/"
    try:
        httpd, _core = create_server(args.port, args.host, args.base_dir or None, args.web_dir or None)
    except OSError as e:
        # Another Deck instance already owns the port: just bring up its page again.
        if _probe_existing(args.port, "127.0.0.1"):
            print(f"{APP_NAME} 已经在运行：{url}", flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            return 0
        print(f"无法监听 {args.host}:{args.port}：{e}", flush=True)
        return 1
    print(f"{APP_NAME} {APP_VERSION} running at {url}", flush=True)
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            if CORE and CORE.proc and CORE.proc.poll() is None:
                CORE.stop_service()
        except Exception:
            pass


if __name__ == "__main__":
    main()
