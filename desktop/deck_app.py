"""Basalt Deck 2.0 — native desktop app (Qt 6 / PySide6). Shares the local backend with the web UI."""
import copy
import ctypes
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from PySide6.QtCore import QByteArray, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow, QMenu, QMessageBox, QPushButton,
                               QScrollArea, QSizePolicy, QStackedWidget, QSystemTrayIcon, QVBoxLayout, QWidget)

import api
import icons
import theme
from page_chat import ChatPage
from page_dashboard import DashboardPage
from page_misc import ConnectPage, LogsPage, SettingsPage
from page_models import ModelsPage
from page_monitor import MonitorPage
from page_preflight import PreflightPage
from theme import qc, rgba
from ui_kit import HBox, Pill, Tag, Toast, VBox, icon_button, label

FROZEN = bool(getattr(sys, "frozen", False))
APP_NAME = "Basalt Deck"
APP_VERSION = "2.1.3"
BASE = Path(sys.executable).resolve().parent if FROZEN else HERE.parent
RES_DIR = Path(getattr(sys, "_MEIPASS", "")) if FROZEN and getattr(sys, "_MEIPASS", "") else BASE
DATA_DIR = BASE / "data"
UI_STATE_FILE = DATA_DIR / "desktop_ui.json"
CHAT_FILE = DATA_DIR / "desktop_chats.json"

VIEW_META = {
    "dashboard": ("总览", "一眼看清引擎、显存、内存和正在跑的模型"),
    "models": ("模型与预设", "选模型、套预设、调上下文和 KV 精度"),
    "preflight": ("内存预检", "启动前先算账，确认放得下再开跑"),
    "chat": ("对话测试", "直接和模型聊天，实时看速度"),
    "monitor": ("实时监控", "官方看板：预填充、请求详情、排队与专家分布"),
    "logs": ("服务日志", "Basalt 与 Deck 的原始输出"),
    "connect": ("接入客户端", "复制即用的接入信息和代码"),
    "settings": ("设置", "引擎、显存/内存保底、密钥、外观与更新"),
}
NAV = [
    ("group", "工作台"),
    ("dashboard", "总览", "dashboard"),
    ("models", "模型与预设", "cube"),
    ("preflight", "内存预检", "gauge"),
    ("chat", "对话测试", "chat"),
    ("monitor", "实时监控", "monitor"),
    ("group", "工具"),
    ("logs", "服务日志", "terminal"),
    ("connect", "接入客户端", "plug"),
    ("settings", "设置", "settings"),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Basalt Deck · 本地推理控制台")
        icon_path = RES_DIR / "web" / "favicon.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.setMinimumSize(1180, 740)
        self.resize(1420, 920)
        # ---- state
        self.ui_state = self._load_json(UI_STATE_FILE, {})
        self.chat_store = self._load_json(CHAT_FILE, {})
        theme.set_theme(self.ui_state.get("theme", "dark"))
        self.speed_memory = self.ui_state.get("speed_memory")
        self.active_idx = int(self.ui_state.get("active_idx", 0))
        self.boot = None
        self.status = {}
        self.draft = {"models": []}
        self.preflight = None
        self.view = "dashboard"
        self.backend_ready = False
        self.backend_down = False
        self.prev_state = None
        self._reconnect_timer = QTimer(self)
        self._reconnect_timer.setInterval(5000)
        self._reconnect_timer.timeout.connect(self._try_reconnect)
        self._quitting = False
        self._tray_notified = False
        self.poller = api.Poller(1.5)
        self.poller.status.connect(self.on_status)
        self.poller.backend_down.connect(self.on_backend_down)
        # ---- ui
        self._build_ui()
        self._build_tray()
        self._restore_geometry()
        self.toast_widget = Toast(self)
        self.apply_theme()
        QTimer.singleShot(80, self._startup)

    # ------------------------------------------------------------------ persistence
    def _load_json(self, path, default):
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception:
            return default

    def _save_json(self, path, obj):
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception:
            pass

    def save_ui_state(self):
        geo = self.saveGeometry().toBase64().data().decode("ascii")
        self.ui_state.update({
            "theme": theme.theme_name(),
            "geometry": geo,
            "speed_memory": self.speed_memory,
            "active_idx": self.active_idx,
        })
        self._save_json(UI_STATE_FILE, self.ui_state)

    def save_chats(self):
        self._save_json(CHAT_FILE, self.chat_store)

    def _restore_geometry(self):
        geo = self.ui_state.get("geometry")
        if geo:
            try:
                self.restoreGeometry(QByteArray.fromBase64(geo.encode("ascii")))
            except Exception:
                pass

    # ------------------------------------------------------------------ ui skeleton
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = HBox(root, (0, 0, 0, 0), 0)
        # ---------------- sidebar
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(226)
        sv = VBox(side, (14, 18, 14, 14), 4)
        brand = HBox(spacing=10)
        mark = QLabel()
        mark.setFixedSize(38, 38)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pm = icons.render_pixmap("cube", theme.C["accent"], size=26)
        mark.setPixmap(pm)
        mark.setStyleSheet(f"background:{rgba(theme.C['accent'], 0.16)}; border:1px solid {rgba(theme.C['accent'], 0.35)}; border-radius:11px;")
        brand.addWidget(mark)
        bcol = VBox(spacing=0)
        bcol.addWidget(label("Basalt Deck", "brandName"))
        bcol.addWidget(label("本地推理控制台", "brandSub"))
        brand.addLayout(bcol, 1)
        brand_wrap = QWidget()
        brand_wrap.setLayout(brand)
        sv.addWidget(brand_wrap)
        sv.addSpacing(12)
        self.nav_btns = {}
        for item in NAV:
            if item[0] == "group":
                sv.addWidget(label(item[1], "navLabel"))
                continue
            key, text, icon_name = item
            b = QPushButton(f"  {text}")
            b.setObjectName("navBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(40)
            b.setIcon(icons.icon(icon_name, theme.C["text2"], 17))
            b.setIconSize(QSize(17, 17))
            b.clicked.connect(lambda _=False, k=key: self.navigate(k))
            self.nav_btns[key] = b
            sv.addWidget(b)
        sv.addStretch(1)
        # engine status box
        self.side_engine = QFrame()
        self.side_engine.setObjectName("sideEngine")
        sev = VBox(self.side_engine, (12, 10, 12, 10), 2)
        seh = HBox(spacing=7)
        self.side_dot = QLabel()
        self.side_dot.setFixedSize(8, 8)
        seh.addWidget(self.side_dot)
        self.side_title = label("Basalt —", "factVal")
        seh.addWidget(self.side_title)
        seh.addStretch(1)
        sev.addLayout(seh)
        self.side_sub = label("正在连接…", "dim")
        sev.addWidget(self.side_sub)
        sv.addWidget(self.side_engine)
        self.quit_btn = QPushButton("  退出 Basalt Deck")
        self.quit_btn.setObjectName("sideQuit")
        self.quit_btn.setIcon(icons.icon("power", theme.C["text3"], 16))
        self.quit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.quit_btn.setFixedHeight(38)
        self.quit_btn.clicked.connect(self.quit_app)
        sv.addWidget(self.quit_btn)
        outer.addWidget(side)
        # ---------------- main column
        main = QWidget()
        mv = VBox(main, (0, 0, 0, 0), 0)
        # topbar
        top = QFrame()
        top.setObjectName("topbar")
        top.setFixedHeight(70)
        th = HBox(top, (26, 0, 22, 0), 10)
        tcol = VBox(spacing=1)
        self.page_title = label("总览", "pageTitle")
        self.page_sub = label("正在连接本地引擎…", "pageSub")
        tcol.addWidget(self.page_title)
        tcol.addWidget(self.page_sub)
        th.addLayout(tcol, 1)
        self.hw_pill = QFrame()
        self.hw_pill.setObjectName("hwPill")
        self.hw_pill.setFixedHeight(34)
        hl = HBox(self.hw_pill, (11, 0, 12, 0), 7)
        self.hw_dot = QLabel()
        self.hw_dot.setFixedSize(8, 8)
        hl.addWidget(self.hw_dot)
        self.hw_text = label("", "hwPillText")
        hl.addWidget(self.hw_text)
        th.addWidget(self.hw_pill)
        self.theme_btn = icon_button("sun", "切换明暗主题", 16)
        self.theme_btn.clicked.connect(self.toggle_theme)
        th.addWidget(self.theme_btn)
        self.svc_pill = Pill("连接中", "idle")
        th.addWidget(self.svc_pill)
        self.top_btn = QPushButton("  启动服务")
        self.top_btn.setObjectName("primary")
        self.top_btn.setIcon(icons.icon("play", "#ffffff", 14))
        self.top_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_btn.setFixedHeight(36)
        self.top_btn.setMinimumWidth(112)
        self.top_btn.clicked.connect(self._on_top_action)
        th.addWidget(self.top_btn)
        self.restart_btn = icon_button("refresh", "重启服务", 16)
        self.restart_btn.clicked.connect(self.restart_service)
        th.addWidget(self.restart_btn)
        mv.addWidget(top)
        # pages stack
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("QStackedWidget { background: transparent; }")
        mv.addWidget(self.stack, 1)
        outer.addWidget(main, 1)
        self._create_pages()
        self.navigate("dashboard")

    def _wrap_scroll(self, page):
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.Shape.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sa.setStyleSheet("QScrollArea { background: transparent; border: 0; }")
        holder = QWidget()
        holder.setObjectName("pageBody")
        v = QVBoxLayout(holder)
        v.setContentsMargins(24, 20, 24, 26)
        v.setSpacing(0)
        v.addWidget(page)
        sa.setWidget(holder)
        return sa

    def _create_pages(self):
        self.pages = {}
        self.page_wrappers = {}
        specs = [
            ("dashboard", DashboardPage(self), True),
            ("models", ModelsPage(self), True),
            ("preflight", PreflightPage(self), True),
            ("chat", ChatPage(self), False),
            ("monitor", MonitorPage(self), True),
            ("logs", LogsPage(self), True),
            ("connect", ConnectPage(self), True),
            ("settings", SettingsPage(self), True),
        ]
        for key, page, scroll in specs:
            wrapper = self._wrap_scroll(page) if scroll else self._pad_page(page)
            self.pages[key] = page
            self.page_wrappers[key] = wrapper
            self.stack.addWidget(wrapper)

    def _pad_page(self, page):
        holder = QWidget()
        holder.setObjectName("pageBody")
        v = QVBoxLayout(holder)
        v.setContentsMargins(24, 20, 24, 22)
        v.setSpacing(0)
        v.addWidget(page)
        return holder

    def _destroy_pages(self):
        for key, page in list(self.pages.items()):
            try:
                if hasattr(page, "shutdown"):
                    page.shutdown()
                if hasattr(page, "on_hide"):
                    page.on_hide()
            except Exception:
                pass
            self.stack.removeWidget(self.page_wrappers[key])
            self.page_wrappers[key].deleteLater()
        self.pages = {}
        self.page_wrappers = {}

    # ------------------------------------------------------------------ tray
    def _build_tray(self):
        self.tray = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        icon = QIcon(str(RES_DIR / "web" / "favicon.ico"))
        self.tray = QSystemTrayIcon(icon, self)
        self.tray.setToolTip("Basalt Deck · 本地推理控制台")
        menu = QMenu(self)
        self.tray_menu = menu
        a_show = QAction("显示主窗口", self)
        a_show.triggered.connect(self._show_from_tray)
        a_start = QAction("启动服务", self)
        a_start.triggered.connect(self.start_service)
        a_stop = QAction("停止服务", self)
        a_stop.triggered.connect(self.stop_service)
        a_quit = QAction("退出 Basalt Deck", self)
        a_quit.triggered.connect(self.quit_app)
        menu.addAction(a_show)
        menu.addSeparator()
        menu.addAction(a_start)
        menu.addAction(a_stop)
        menu.addSeparator()
        menu.addAction(a_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger, QSystemTrayIcon.ActivationReason.DoubleClick):
            self._show_from_tray()

    def _show_from_tray(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, ev):
        if self._quitting:
            ev.accept()
            return
        if self.tray is not None and self.ui_state.get("close_to_tray", True):
            ev.ignore()
            self.hide()
            if not self._tray_notified:
                self._tray_notified = True
                self.tray.showMessage("Basalt Deck", "已最小化到托盘，模型服务继续运行。右键托盘图标可退出。", QSystemTrayIcon.MessageIcon.Information, 3500)
            return
        self._quitting = True
        self._shutdown_desktop()
        ev.accept()

    def _shutdown_desktop(self):
        self.save_ui_state()
        try:
            self.poller.stop()
            self.poller.wait(1200)
        except Exception:
            pass
        try:
            if hasattr(self.pages.get("chat"), "shutdown"):
                self.pages["chat"].shutdown()
        except Exception:
            pass
        try:
            if self.tray is not None:
                self.tray.hide()
        except Exception:
            pass

    def quit_app(self):
        """Sidebar / tray quit: stop Deck-managed service + backend, then exit (same as web version)."""
        if self._quitting:
            return
        svc = ((self.status or {}).get("service") or {})
        state = svc.get("state") or "stopped"
        if state in ("ready", "starting", "loading") and svc.get("owned", True):
            box = QMessageBox(self)
            box.setWindowTitle("退出 Basalt Deck")
            box.setIcon(QMessageBox.Icon.Question)
            box.setText("退出会同时停止正在运行的 Basalt 模型服务。")
            box.setInformativeText("想让模型继续跑，点「取消」，再点窗口右上角的 × 最小化到系统托盘即可。")
            b_quit = box.addButton("退出并停止服务", QMessageBox.ButtonRole.DestructiveRole)
            b_cancel = box.addButton("取消", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(b_cancel)
            box.exec()
            if box.clickedButton() is not b_quit:
                return
        self._quitting = True
        self.toast("正在退出 Basalt Deck，停止托管中的服务…", "info", 2500)

        def done(_res):
            QTimer.singleShot(400, self._finish_quit)

        def fail(_msg):
            QTimer.singleShot(200, self._finish_quit)

        api.run_async(lambda: api.http_json("POST", "/api/shutdown", {"stop_service": True}, timeout=10), done, fail)

    def _finish_quit(self):
        self._shutdown_desktop()
        QApplication.instance().quit()

    # ------------------------------------------------------------------ startup / backend
    def _startup(self):
        self.page_sub.setText("正在连接本地后端…")
        api.run_async(lambda: api.ensure_backend(25.0), self._on_backend_ready, self._on_backend_fail)

    def _on_backend_ready(self, ok):
        if not ok:
            self._on_backend_fail("本地后端没有启动成功")
            return
        self.backend_ready = True
        self.backend_down = False
        self.reload_bootstrap(start_poll=True)

    def _on_backend_fail(self, msg):
        self.backend_ready = False
        self.svc_pill.set_state("后端离线", "danger")
        self.page_sub.setText(f"本地后端不可用：{msg}")
        self.toast(f"本地后端不可用：{msg}", "error", 5000)
        self._reconnect_timer.start()

    def _try_reconnect(self):
        if self.backend_ready:
            self._reconnect_timer.stop()
            return

        def done(ok):
            if ok:
                self._reconnect_timer.stop()
                self._on_backend_ready(True)

        api.run_async(lambda: api.ensure_backend(6.0), done, lambda _m: None)

    def on_backend_down(self):
        if self.backend_down:
            return
        self.backend_down = True
        self.backend_ready = False
        self.svc_pill.set_state("后端离线", "danger")
        self.toast("与本地后端的连接断开了，正在自动重连…", "warn", 4000)
        self._reconnect_timer.start()

    def reload_bootstrap(self, start_poll=False):
        def done(boot):
            if not isinstance(boot, dict) or not boot.get("app"):
                self._on_backend_fail("后端返回了异常数据")
                return
            self.boot = boot
            self.draft = copy.deepcopy(boot.get("draft") or {"models": []})
            self.preflight = boot.get("preflight")
            if self.active_idx >= len(self.draft.get("models") or []):
                self.active_idx = 0
            self._rebuild_all_pages()
            if start_poll and not self.poller.isRunning():
                self.poller.start()
            self._load_status_once()

        api.run_async(lambda: api.http_json("GET", "/api/bootstrap", timeout=10), done,
                      lambda m: self._on_backend_fail(m))

    def _load_status_once(self):
        def done(st):
            if isinstance(st, dict) and not st.get("network"):
                self.on_status(st)
        api.run_async(lambda: api.http_json("GET", "/api/status", timeout=8), done, lambda _m: None)

    def _rebuild_all_pages(self):
        cur = self.view
        self._destroy_pages()
        while self.stack.count():
            w = self.stack.widget(0)
            self.stack.removeWidget(w)
            w.deleteLater()
        self._create_pages()
        self._set_nav(cur)
        self._refresh_chrome()

    # ------------------------------------------------------------------ status
    def on_status(self, st):
        self.status = st
        if self.backend_down:
            self.backend_down = False
            self.backend_ready = True
            self.reload_bootstrap()
            return
        svc = st.get("service") or {}
        state = svc.get("state") or "stopped"
        if self.prev_state is not None and state != self.prev_state:
            if state == "ready" and self.prev_state in ("starting", "loading", "stopped", "error", "external"):
                self.toast(f"{svc.get('model') or '模型'} 已加载完成，可以开始对话了", "ok", 3500)
            elif state == "error":
                self.toast(svc.get("message") or "启动失败，请查看服务日志", "error", 5000)
            elif state in ("starting", "loading") and self.prev_state in ("stopped", "error"):
                self.toast("正在启动 Basalt 服务…", "info", 2200)
        self.prev_state = state
        self._refresh_chrome()
        page = self.pages.get(self.view)
        if page is not None and self.view != "dashboard":
            page.refresh()

    def _refresh_chrome(self):
        st = self.status or {}
        svc = st.get("service") or {}
        live = st.get("live") or {}
        hw = st.get("hardware") or {}
        gpu = (hw.get("gpus") or [{}])[0]
        ram = hw.get("ram") or {}
        state = svc.get("state", "stopped")
        meta = api.STATE_META.get(state, api.STATE_META["stopped"])
        op = state in ("ready", "external")
        busy = state in ("starting", "loading", "stopping")
        # page title/sub
        title, sub = VIEW_META.get(self.view, VIEW_META["dashboard"])
        self.page_title.setText(title)
        self.page_sub.setText(sub)
        # service pill
        if self.backend_down or not self.backend_ready:
            self.svc_pill.set_state("连接中" if not self.backend_down else "后端离线", "idle" if not self.backend_down else "danger")
        elif state == "ready":
            self.svc_pill.set_state("服务已就绪", "ok")
        elif state == "external":
            self.svc_pill.set_state("外部服务", "ok")
        elif state == "loading":
            pct = svc.get("percent")
            self.svc_pill.set_state(f"加载中 {round(float(pct))}%" if pct is not None else "加载中", "warn")
        elif state in ("starting", "stopping"):
            self.svc_pill.set_state("启动中" if state == "starting" else "停止中", "warn")
        elif state == "error":
            self.svc_pill.set_state("启动失败", "danger")
        else:
            self.svc_pill.set_state("服务未启动", "idle")
        # top button
        if state in ("stopped", "error"):
            self.top_btn.setText("  启动服务")
            self.top_btn.setIcon(icons.icon("play", "#ffffff", 14))
            self._style_btn(self.top_btn, "primary")
            self.top_btn.setEnabled(self.backend_ready)
        elif op:
            self.top_btn.setText("  停止服务")
            self.top_btn.setIcon(icons.icon("square", theme.C["danger_text"], 13))
            self._style_btn(self.top_btn, "danger")
            self.top_btn.setEnabled(True)
        else:
            self.top_btn.setText("  加载中…")
            self.top_btn.setIcon(icons.icon("refresh", theme.C["text3"], 14))
            self._style_btn(self.top_btn, "outline")
            self.top_btn.setEnabled(False)
        self.restart_btn.setEnabled(op and not busy)
        # hw pill
        total_mib = float(gpu.get("mem_total_mib") or 0)
        used_mib = float(gpu.get("mem_used_mib") or 0)
        if total_mib:
            self.hw_text.setText(f"{api.short_gpu(gpu.get('name'))} · {used_mib / 1024:.1f} / {total_mib / 1024:.1f} GB")
            pct = used_mib / total_mib if total_mib else 0
            col = theme.C["accent"] if pct < 0.92 else theme.C["danger"]
            self.hw_dot.setStyleSheet(f"background:{col}; border-radius:4px;")
        # sidebar engine box
        inst = (self.boot or {}).get("install") or {}
        self.side_title.setText(f"Basalt {inst.get('version', '—') if inst else '—'}")
        col = {"ok": theme.C["ok"], "warn": theme.C["warn"], "danger": theme.C["danger"]}.get(meta["tone"], theme.C["text3"])
        self.side_dot.setStyleSheet(f"background:{col}; border-radius:4px;")
        if op:
            self.side_sub.setText(f"{meta['label']} · {api.fmt_gb_mib(used_mib)} 显存")
        else:
            self.side_sub.setText(meta["label"])

    def _style_btn(self, btn, obj):
        btn.setObjectName(obj)
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def _on_top_action(self):
        st = self.status or {}
        state = (st.get("service") or {}).get("state", "stopped")
        if state in ("stopped", "error"):
            self.start_service()
        elif state in ("ready", "external"):
            self.stop_service()
        else:
            self.navigate("logs")

    # ------------------------------------------------------------------ navigation
    def navigate(self, key):
        if key not in self.pages:
            key = "dashboard"
        prev = self.pages.get(self.view)
        if prev is not None and key != self.view and hasattr(prev, "on_hide"):
            try:
                prev.on_hide()
            except Exception:
                pass
        self.view = key
        self.stack.setCurrentWidget(self.page_wrappers[key])
        self._set_nav(key)
        page = self.pages.get(key)
        if page is not None:
            try:
                if hasattr(page, "on_show"):
                    page.on_show()
                page.refresh()
            except Exception as e:  # noqa: BLE001
                print("page refresh error:", e, file=sys.stderr)
        self._refresh_chrome()

    def _set_nav(self, key):
        for k, b in self.nav_btns.items():
            b.setChecked(k == key)
            col = theme.C["accent"] if k == key else theme.C["text2"]
            icon_name = next((n[2] for n in NAV if n[0] == k), "circle")
            b.setIcon(icons.icon(icon_name, col, 17))

    # ------------------------------------------------------------------ actions
    def is_operational(self):
        return ((self.status or {}).get("service") or {}).get("state") in ("ready", "external")

    def start_service(self, model=None):
        if not self.backend_ready:
            self.toast("本地后端还没连接上，稍等一下…", "warn")
            return
        draft = copy.deepcopy(self.draft or {})
        if model:
            draft["start_model"] = model
            self.draft = copy.deepcopy(draft)
        self.toast(f"正在启动 Basalt 服务（{model}）…" if model else "正在启动 Basalt 服务…", "info", 2000)
        payload = {"draft": draft}
        if model:
            payload["model"] = model

        def done(res):
            if not res.get("ok"):
                self.toast(res.get("message") or "启动失败", "error", 4500)
            elif res.get("message"):
                self.toast(res.get("message"), "ok", 2400)
        api.run_async(lambda: api.http_json("POST", "/api/service/start", payload, timeout=30), done,
                      lambda m: self.toast(f"启动失败：{m}", "error"))

    def stop_service(self):
        def done(res):
            self.toast(res.get("message") or ("已停止服务" if res.get("ok") else "停止失败"), "ok" if res.get("ok") else "error")
        api.run_async(lambda: api.http_json("POST", "/api/service/stop", {}, timeout=30), done,
                      lambda m: self.toast(f"停止失败：{m}", "error"))

    def restart_service(self, model=None):
        if not self.is_operational():
            return
        self.toast("正在重启服务…", "info", 2000)
        payload = {"draft": self.draft}
        if model:
            payload["model"] = model

        def done(res):
            if not res.get("ok"):
                self.toast(res.get("message") or "重启失败", "error", 4500)
        api.run_async(lambda: api.http_json("POST", "/api/service/restart", payload, timeout=40), done,
                      lambda m: self.toast(f"重启失败：{m}", "error"))

    def control(self, action, model):
        def done(res):
            self.toast(res.get("message") or ("操作完成" if res.get("ok") else "操作失败"), "ok" if res.get("ok") else "error")
        api.run_async(lambda: api.http_json("POST", "/api/control", {"action": action, "model": model}, timeout=25), done,
                      lambda m: self.toast(f"操作失败：{m}", "error"))

    def open_official(self):
        """Open the official Basalt stats page / console in the browser."""
        state = ((self.status or {}).get("service") or {}).get("state", "stopped")
        if state in ("stopped", "error"):
            self.toast("服务还没有启动，启动后再打开官方看板。", "warn")
            return

        def done(res):
            if not res.get("ok"):
                self.toast(res.get("message") or "无法打开官方看板", "warn")

        api.run_async(lambda: api.http_json("POST", "/api/open", {"target": "official"}, timeout=8), done,
                      lambda m: self.toast(f"打开失败：{m}", "error"))

    def open_url(self, target):
        api.run_async(lambda: api.http_json("POST", "/api/open", {"target": target}, timeout=8), lambda _r: None, lambda _m: None)

    def post_draft(self, draft, on_done=None, on_fail=None):
        def done(res):
            if isinstance(res, dict) and res.get("ok") and res.get("draft"):
                self.draft = copy.deepcopy(res["draft"])
                if self.boot is not None:
                    self.boot["draft"] = copy.deepcopy(res["draft"])
            if on_done:
                on_done(res)
        api.run_async(lambda: api.http_json("POST", "/api/draft", {"draft": draft}, timeout=12), done,
                      on_fail or (lambda m: self.toast(f"保存失败：{m}", "error")))

    def refresh_catalog(self):
        def done(res):
            if isinstance(res, dict) and res.get("app"):
                self.boot = res
                self.draft = copy.deepcopy(res.get("draft") or self.draft)
                self.preflight = res.get("preflight")
                self._rebuild_all_pages()
                self.toast("已重新扫描模型目录", "ok")
            else:
                self.toast(res.get("message") or "扫描失败", "error")
        api.run_async(lambda: api.http_json("POST", "/api/refresh", {}, timeout=20), done,
                      lambda m: self.toast(f"扫描失败：{m}", "error"))

    def reload_bootstrap_only(self):
        self.reload_bootstrap()

    def on_draft_changed(self):
        if self.view == "models":
            self.pages["models"].rebuild()
        if "dashboard" in self.pages:
            self.pages["dashboard"].refresh()

    def on_preflight_changed(self):
        if "dashboard" in self.pages:
            self.pages["dashboard"].refresh()
        if self.view == "preflight":
            self.pages["preflight"].refresh()

    def model_status(self, alias):
        st = self.status
        if not st:
            return {"text": "待启动", "tone": "", "raw": "unloaded"}
        svc = st.get("service") or {}
        if svc.get("auth_error"):
            return {"text": "需要密钥", "tone": "warn", "raw": "auth"}
        if svc.get("state") in ("stopped", "error"):
            return {"text": "待启动", "tone": "", "raw": "unloaded"}
        if svc.get("state") in ("starting", "loading"):
            return {"text": "加载中", "tone": "warn", "raw": "loading"}
        models = st.get("models") or []
        m = next((x for x in models if x.get("id") == alias), None)
        if m is None and svc.get("state") == "external":
            loaded = [x for x in models if x.get("status") == "loaded" or x.get("asleep")]
            if len(loaded) == 1 and len((self.draft or {}).get("models") or []) == 1:
                m = loaded[0]
        if m is None:
            return {"text": "未加载", "tone": "", "raw": "unloaded"}
        if m.get("asleep"):
            return {"text": "休眠中", "tone": "info", "raw": "asleep"}
        if m.get("status") == "loaded":
            return {"text": "已加载", "tone": "ok", "raw": "loaded"}
        return {"text": "未加载", "tone": "", "raw": "unloaded"}

    # ------------------------------------------------------------------ misc ui
    def copy_text(self, text, what="内容"):
        try:
            cb = QApplication.clipboard()
            cb.setText(str(text or ""))
            self.toast(f"{what} 已复制", "ok", 1800)
        except Exception:
            self.toast("复制失败", "error")

    def toast(self, text, tone="info", ms=3200):
        try:
            self.toast_widget.show_message(str(text), tone, ms)
        except Exception:
            print("[toast]", text)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        if hasattr(self, "toast_widget") and self.toast_widget.isVisible():
            self.toast_widget.reposition()

    # ------------------------------------------------------------------ theme
    def toggle_theme(self):
        self.set_theme("light" if theme.theme_name() == "dark" else "dark")

    def set_theme(self, name):
        name = "light" if name == "light" else "dark"
        if name == theme.theme_name():
            return
        chat = self.pages.get("chat")
        if chat is not None and hasattr(chat, "_is_streaming") and chat._is_streaming():
            self.toast("正在生成中，等回复结束再切换主题。", "warn")
            return
        theme.set_theme(name)
        self.ui_state["theme"] = name
        self.save_ui_state()
        self.apply_theme()
        api.run_async(lambda: api.http_json("POST", "/api/settings", {"theme": name}, timeout=6), lambda _r: None, lambda _m: None)

    def apply_theme(self):
        app = QApplication.instance()
        app.setStyleSheet(theme.build_qss())
        icons._cache.clear()
        # update icons on persistent chrome widgets
        self.theme_btn.setIcon(icons.icon("moon" if theme.theme_name() == "dark" else "sun", theme.C["text2"], 16))
        self.restart_btn.setIcon(icons.icon("refresh", theme.C["text2"], 16))
        self.quit_btn.setIcon(icons.icon("power", theme.C["text3"], 16))
        self._set_nav(self.view)
        # rebuild pages so custom-painted widgets and inline styles pick up new colors
        if getattr(self, "pages", None):
            self._rebuild_all_pages()
        self._refresh_chrome()
        self.update()


def main():
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Basalt.Deck.Desktop.2")
        except Exception:
            pass
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName("Basalt Deck")
    app.setApplicationDisplayName("Basalt Deck")
    app.setStyle("Fusion")
    app.setFont(theme.app_font(13))
    icon_path = RES_DIR / "web" / "favicon.ico"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
