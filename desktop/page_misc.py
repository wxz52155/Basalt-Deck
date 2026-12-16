"""服务日志 / 接入客户端 / 设置 pages."""
import copy
import html
import json

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy,
                               QSpinBox, QTextBrowser, QVBoxLayout, QWidget)

import api
import icons
import theme
from theme import qc, rgba
from ui_kit import Card, HBox, Tag, VBox, icon_label, label

LEVEL_LABELS = {"all": "全部", "info": "信息", "ok": "就绪", "warn": "警告", "error": "错误"}


# ============================================================================ logs
class LogsPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.lines = []
        self.level = "all"
        self.run_id = None
        self._build()
        self.app.poller.logs.connect(self._on_logs)

    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 12)
        bar = QFrame()
        bar.setObjectName("logToolbar")
        bh = HBox(bar, (12, 9, 12, 9), 8)
        self.level_btns = {}
        for key, text in LEVEL_LABELS.items():
            b = QPushButton(text)
            b.setObjectName("pillBtn")
            b.setCheckable(True)
            b.setChecked(key == "all")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=key: self._set_level(k))
            self.level_btns[key] = b
            bh.addWidget(b)
        bh.addSpacing(6)
        self.search = QLineEdit()
        self.search.setPlaceholderText("搜索日志内容…")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(lambda _t: self._render())
        bh.addWidget(self.search, 1)
        self.follow = QCheckBox("自动跟随")
        self.follow.setChecked(True)
        bh.addWidget(self.follow)
        copy_btn = QPushButton("复制全部")
        copy_btn.setObjectName("outline")
        copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        copy_btn.clicked.connect(self._copy_all)
        bh.addWidget(copy_btn)
        root.addWidget(bar)

        card = Card("card", (14, 12, 14, 12), 8)
        self.view = QTextBrowser()
        self.view.setObjectName("logView")
        self.view.setOpenExternalLinks(False)
        self.view.setMinimumHeight(460)
        self.view.setStyleSheet(f"QTextBrowser {{ background:{theme.C['terminal_bg']}; color:#d6dde8; border:1px solid {rgba(theme.C['border'], theme.C['border_a'])}; border-radius:12px; padding:8px; font-family:'Cascadia Code','Consolas',monospace; font-size:11.5px; }}")
        card.body.addWidget(self.view, 1)
        self.foot = label("", "dim")
        card.body.addWidget(self.foot)
        root.addWidget(card, 1)

    def on_show(self):
        self.app.poller.reset_logs()
        self.lines = []
        self.app.poller.want_logs = True
        self._render()

    def on_hide(self):
        self.app.poller.want_logs = False

    def refresh(self):
        # Logs arrive through poller.logs; nothing to pull here.
        pass

    def _set_level(self, key):
        self.level = key
        for k, b in self.level_btns.items():
            b.setChecked(k == key)
        self._render()

    def _on_logs(self, lg):
        rid = lg.get("run_id")
        if rid != self.run_id:
            self.run_id = rid
            self.lines = []
        seen = {l.get("seq") for l in self.lines}
        for l in lg.get("lines") or []:
            if l.get("seq") not in seen:
                self.lines.append(l)
        if len(self.lines) > 2000:
            self.lines = self.lines[-2000:]
        self._log_file = lg.get("log_file") or ""
        if self.isVisible():
            self._render()

    def _render(self):
        q = (self.search.text() or "").strip().lower()
        c = theme.C
        colors = {"info": "#b9c3d0", "ok": c["ok"], "warn": c["warn"], "error": c["danger"], "deck": c["accent"]}
        rows = []
        for l in self.lines:
            lvl = l.get("level") or "info"
            if self.level != "all" and lvl != self.level:
                continue
            text = str(l.get("text") or "")
            if q and q not in text.lower():
                continue
            col = colors.get(lvl, colors["info"])
            if l.get("source") == "deck":
                col = colors["deck"]
            ts = api.fmt_clock(l.get("t"))
            rows.append(
                f"<div style='white-space:pre-wrap; margin:1px 0;'>"
                f"<span style='color:#5c6675;'>{ts}</span> "
                f"<span style='color:{col};'>{html.escape(text)}</span></div>"
            )
        body = "".join(rows) if rows else "<div style='color:#6f7a89;'>还没有日志。启动服务后，这里会滚动显示最新动态。</div>"
        self.view.setHtml(f"<body style='margin:0;'>{body}</body>")
        if self.follow.isChecked():
            bar = self.view.verticalScrollBar()
            bar.setValue(bar.maximum())
        self.foot.setText(f"共 {len(self.lines)} 行" + (f" · 日志文件：{getattr(self, '_log_file', '')}" if getattr(self, "_log_file", "") else ""))

    def _copy_all(self):
        text = "\n".join(f"{api.fmt_clock(l.get('t'))} [{l.get('level', 'info')}] {l.get('text', '')}" for l in self.lines)
        self.app.copy_text(text, "全部日志")


# ============================================================================ connect
class ConnectPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self._build()
        self.refresh()

    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 14)
        # endpoints
        ep = Card("card", (18, 16, 18, 16), 10)
        eh = HBox(spacing=8)
        eh.addWidget(icon_label("plug", tone="accent", size=16))
        eh.addWidget(label("接入信息", "cardTitle"))
        eh.addStretch(1)
        self.ep_pill = Tag("待启动", "plain")
        eh.addWidget(self.ep_pill)
        ep.body.addLayout(eh)
        ep.body.addWidget(label("任何支持 OpenAI 或 Anthropic 接口的客户端都可以直接连本地服务。", "cardSub", wrap=True))
        self.ep_box = VBox(spacing=8)
        ep.body.addLayout(self.ep_box)
        root.addWidget(ep)

        # snippets
        sn = Card("card", (18, 16, 18, 16), 10)
        sh = HBox(spacing=8)
        sh.addWidget(icon_label("code", tone="accent", size=16))
        sh.addWidget(label("代码片段", "cardTitle"))
        sh.addStretch(1)
        sn.body.addLayout(sh)
        self.tabs = HBox(spacing=6)
        self.tab_btns = {}
        self.code_view = QTextBrowser()
        self.code_view.setMinimumHeight(240)
        self.code_view.setStyleSheet(f"QTextBrowser {{ background:{theme.C['terminal_bg']}; color:#d6dde8; border:1px solid {rgba(theme.C['border'], theme.C['border_a'])}; border-radius:12px; padding:10px; font-family:'Cascadia Code','Consolas',monospace; font-size:11.5px; }}")
        for key, text in (("openai", "OpenAI Python SDK"), ("claude", "Claude Code / Anthropic SDK"), ("generic", "通用 OpenAI 兼容客户端"), ("curl", "curl")):
            b = QPushButton(text)
            b.setObjectName("pillBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=key: self._show_tab(k))
            self.tab_btns[key] = b
            self.tabs.addWidget(b)
        self.tabs.addStretch(1)
        self.copy_code = QPushButton("复制代码")
        self.copy_code.setObjectName("outline")
        self.copy_code.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_code.clicked.connect(lambda: self.app.copy_text(self._snippets.get(self._tab, ""), "代码片段"))
        self.tabs.addWidget(self.copy_code)
        sn.body.addLayout(self.tabs)
        sn.body.addWidget(self.code_view)
        root.addWidget(sn)
        self._tab = "openai"
        self._snippets = {}
        self._base = "http://127.0.0.1:8080"
        self._alias = "qwen4"
        self._has_key = False

    def _build_snippets(self):
        base, alias, has_key = self._base, self._alias, self._has_key
        key = "<你的 API Key>" if has_key else "basalt"
        models = (self.app.draft or {}).get("models") or []
        model_lines = "\n".join(f"  - {m.get('alias')}  ({api.fmt_ctx(m.get('max_context'))} 上下文, {str(m.get('kv')).upper()} KV)" for m in models) or f"  - {alias}"
        self._snippets = {
            "openai": (
                "from openai import OpenAI\n\n"
                "client = OpenAI(\n"
                f'    base_url="{base}/v1",\n'
                f'    api_key="{key}",  # 未启用密钥时任意非空字符串即可\n'
                ")\n\n"
                "resp = client.chat.completions.create(\n"
                f'    model="{alias}",\n'
                '    messages=[{"role": "user", "content": "你好，用三句话介绍你自己"}],\n'
                ")\n"
                "print(resp.choices[0].message.content)"
            ),
            "claude": (
                "# Claude Code（PowerShell）\n"
                f'$env:ANTHROPIC_BASE_URL="{base}"\n'
                f'$env:ANTHROPIC_AUTH_TOKEN="{key}"\n'
                f'$env:ANTHROPIC_MODEL="{alias}"\n'
                "claude\n\n"
                "# 注意：Anthropic SDK 会自己补 /v1，Base URL 不要带 /v1\n"
                f'# Python: Anthropic(base_url="{base}", api_key="{key}")'
            ),
            "generic": (
                f"Base URL : {base}/v1\n"
                f"API Key  : {key}\n"
                f"Model    : {alias}\n\n"
                "可用模型别名：\n" + model_lines + "\n\n"
                "说明：\n"
                "• 同时兼容 OpenAI /v1/chat/completions、/v1/responses 与 Anthropic /v1/messages\n"
                "• 思考模型的思考过程在 reasoning_content（OpenAI）或 thinking 块（Anthropic）里\n"
                "• 一个服务配置多个模型时，请求哪个别名，Basalt 0.8 会自动换入对应模型"
            ),
            "curl": (
                f'curl {base}/v1/chat/completions \\\n'
                '  -H "Content-Type: application/json" \\\n'
                f'  -H "Authorization: Bearer {key}" \\\n'
                "  -d '{\n"
                f'    "model": "{alias}",\n'
                '    "messages": [{"role": "user", "content": "你好"}],\n'
                '    "stream": false\n'
                "  }'"
            ),
        }

    def _show_tab(self, key):
        self._tab = key
        for k, b in self.tab_btns.items():
            b.setChecked(k == key)
        self.code_view.setPlainText(self._snippets.get(key, ""))

    def refresh(self):
        st = self.app.status or {}
        svc = st.get("service") or {}
        op = self.app.is_operational()
        self._base = (svc.get("base_url") or "http://127.0.0.1:8080").rstrip("/")
        self._alias = svc.get("model") or ((self.app.draft or {}).get("models") or [{}])[0].get("alias") or "qwen4"
        settings = (self.app.boot or {}).get("settings") or {}
        self._has_key = bool(settings.get("has_key"))
        self.ep_pill.setText("可用" if op else "待启动")
        self.ep_pill.set_tone("ok" if op else "plain")
        # rebuild endpoint rows
        while self.ep_box.count():
            item = self.ep_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        rows = [
            ("link", "OpenAI 兼容 Base URL", f"{self._base}/v1", "支持 /v1/chat/completions、/v1/responses、/v1/models，兼容绝大多数本地模型客户端。"),
            ("plug", "Anthropic 兼容 Base URL", self._base, "用于 Claude Code 和 Anthropic SDK。SDK 会自己追加 /v1/messages，所以这里不要带 /v1。"),
            ("cube", "模型别名（Model）", self._alias, "请求里 model 字段填这个别名；一个服务配置多个模型时 Basalt 0.8 会自动换入。"),
            ("key", "访问密钥", settings.get("api_key_masked") if self._has_key else "未设置（无需密钥）", "需要鉴权时在「设置 → 访问密钥」里生成，客户端用 Authorization: Bearer <key>。"),
        ]
        for icon_name, name, value, note in rows:
            box = QFrame()
            box.setObjectName("innerBox")
            v = VBox(box, (13, 10, 13, 10), 5)
            h = HBox(spacing=7)
            h.addWidget(icon_label(icon_name, tone="accent", size=14))
            h.addWidget(label(name, "factVal"))
            h.addStretch(1)
            v.addLayout(h)
            vh = HBox(spacing=8)
            val = label(value, "code", selectable=True)
            val.setWordWrap(True)
            vh.addWidget(val, 1)
            cb = QPushButton()
            cb.setObjectName("miniCopy")
            cb.setIcon(icons.icon("copy", theme.C["text2"], 13))
            cb.setFixedSize(26, 26)
            cb.setCursor(Qt.CursorShape.PointingHandCursor)
            cb.setToolTip("复制")
            cb.clicked.connect(lambda _=False, t=value, n=name: self.app.copy_text(t, n))
            vh.addWidget(cb)
            v.addLayout(vh)
            v.addWidget(label(note, "dim", wrap=True))
            self.ep_box.addWidget(box)
        self._build_snippets()
        self._show_tab(self._tab)


# ============================================================================ settings
class SettingsPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self._build()
        self.refresh()

    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 14)
        # engine info
        eng = Card("card", (18, 16, 18, 16), 10)
        eh = HBox(spacing=8)
        eh.addWidget(icon_label("server", tone="accent", size=16))
        eh.addWidget(label("引擎与目录", "cardTitle"))
        eh.addStretch(1)
        self.eng_tag = Tag("", "ok")
        eh.addWidget(self.eng_tag)
        eng.body.addLayout(eh)
        self.info_grid = VBox(spacing=7)
        eng.body.addLayout(self.info_grid)
        root.addWidget(eng)

        # memory floors (VRAM reserve + RAM reserve)
        res = Card("card", (18, 16, 18, 16), 10)
        rh = HBox(spacing=8)
        rh.addWidget(icon_label("memory", tone="accent", size=16))
        rh.addWidget(label("显存预留与内存保底（防掉速）", "cardTitle"))
        rh.addStretch(1)
        self.res_tag = Tag("", "accent")
        rh.addWidget(self.res_tag)
        res.body.addLayout(rh)
        res.body.addWidget(label("Basalt 0.8 掉速多半是显存被驱动换页、或系统内存被挤占导致的。预留显存给驱动和桌面留余量，内存保底留给系统（引擎的 RAM guard 会守住这条线）。", "cardSub", wrap=True))
        grid = HBox(spacing=12)
        c1 = VBox(spacing=4)
        c1.addWidget(label("预留显存（--vram-reserve-mib）", "dim"))
        self.vram_spin = QSpinBox()
        self.vram_spin.setRange(1024, 32768)
        self.vram_spin.setSingleStep(256)
        self.vram_spin.setSuffix(" MiB")
        self.vram_spin.setToolTip("最少 1024 MiB（1 GB）。预留不足时 Windows 驱动会把显存换页到内存，解码速度会明显掉。")
        c1.addWidget(self.vram_spin)
        grid.addLayout(c1, 1)
        c2 = VBox(spacing=4)
        c2.addWidget(label("内存保底（--ram-reserve-mib）", "dim"))
        self.ram_spin = QSpinBox()
        self.ram_spin.setRange(0, 65536)
        self.ram_spin.setSingleStep(256)
        self.ram_spin.setSuffix(" MiB")
        self.ram_spin.setToolTip("留给系统的内存，默认 2048 MiB；0 表示关闭保护。内存紧张时建议 2048–4096。")
        c2.addWidget(self.ram_spin)
        grid.addLayout(c2, 1)
        res.body.addLayout(grid)
        self.res_note = label("", "dim", wrap=True)
        res.body.addWidget(self.res_note)
        rrow = HBox(spacing=8)
        self.res_btn = QPushButton("  保存并应用")
        self.res_btn.setObjectName("primary")
        self.res_btn.setIcon(icons.icon("save", "#ffffff", 14))
        self.res_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.res_btn.setFixedHeight(36)
        self.res_btn.clicked.connect(self._save_reserves)
        rrow.addWidget(self.res_btn)
        rrow.addStretch(1)
        res.body.addLayout(rrow)
        root.addWidget(res)

        # api key + theme side by side
        row = HBox(spacing=14)
        keyc = Card("card", (18, 16, 18, 16), 10)
        kh = HBox(spacing=8)
        kh.addWidget(icon_label("key", tone="accent", size=16))
        kh.addWidget(label("访问密钥", "cardTitle"))
        kh.addStretch(1)
        keyc.body.addLayout(kh)
        keyc.body.addWidget(label("给 API 加一层保护：客户端请求时带 Authorization: Bearer <key>。", "cardSub", wrap=True))
        self.key_val = label("", "code", selectable=True)
        self.key_val.setStyleSheet(f"background:{theme.C['input_bg']}; border:1px solid {rgba(theme.C['border'], theme.C['border_a'])}; border-radius:9px; padding:8px 10px;")
        keyc.body.addWidget(self.key_val)
        kh2 = HBox(spacing=8)
        b_gen = QPushButton("生成密钥")
        b_gen.setObjectName("primary")
        b_gen.setCursor(Qt.CursorShape.PointingHandCursor)
        b_gen.clicked.connect(lambda: self._apikey("generate"))
        b_copy = QPushButton("复制密钥")
        b_copy.setObjectName("outline")
        b_copy.setCursor(Qt.CursorShape.PointingHandCursor)
        b_copy.clicked.connect(self._copy_key)
        b_clear = QPushButton("清除")
        b_clear.setObjectName("ghost")
        b_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        b_clear.clicked.connect(lambda: self._apikey("clear"))
        kh2.addWidget(b_gen)
        kh2.addWidget(b_copy)
        kh2.addWidget(b_clear)
        kh2.addStretch(1)
        keyc.body.addLayout(kh2)
        self.key_note = label("", "dim", wrap=True)
        keyc.body.addWidget(self.key_note)
        row.addWidget(keyc, 1)

        look = Card("card", (18, 16, 18, 16), 10)
        lh = HBox(spacing=8)
        lh.addWidget(icon_label("sun", tone="accent", size=16))
        lh.addWidget(label("外观与窗口", "cardTitle"))
        lh.addStretch(1)
        look.body.addLayout(lh)
        look.body.addWidget(label("界面主题", "dim"))
        th = HBox(spacing=8)
        self.theme_dark = QPushButton("  暗色")
        self.theme_dark.setObjectName("pillBtn")
        self.theme_dark.setIcon(icons.icon("moon", theme.C["text2"], 14))
        self.theme_dark.setCheckable(True)
        self.theme_dark.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_dark.clicked.connect(lambda: self.app.set_theme("dark"))
        self.theme_light = QPushButton("  亮色")
        self.theme_light.setObjectName("pillBtn")
        self.theme_light.setIcon(icons.icon("sun", theme.C["text2"], 14))
        self.theme_light.setCheckable(True)
        self.theme_light.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_light.clicked.connect(lambda: self.app.set_theme("light"))
        th.addWidget(self.theme_dark)
        th.addWidget(self.theme_light)
        th.addStretch(1)
        look.body.addLayout(th)
        look.body.addSpacing(6)
        self.tray_chk = QCheckBox("关闭窗口时最小化到系统托盘（不退出）")
        self.tray_chk.setChecked(bool(self.app.ui_state.get("close_to_tray", True)))
        self.tray_chk.toggled.connect(self._on_tray_toggle)
        look.body.addWidget(self.tray_chk)
        look.body.addWidget(label("托盘图标右键可以：显示主窗口、启动 / 停止服务、退出。取消勾选后，点窗口关闭按钮会直接退出桌面端（模型服务不会停，可在托盘或网页里停止）。", "dim", wrap=True))
        row.addWidget(look, 1)
        root.addLayout(row)

        # updates + about
        up = Card("card", (18, 16, 18, 16), 10)
        uh = HBox(spacing=8)
        uh.addWidget(icon_label("download", tone="accent", size=16))
        uh.addWidget(label("在线更新与镜像", "cardTitle"))
        uh.addStretch(1)
        self.upd_btn = QPushButton("检查更新")
        self.upd_btn.setObjectName("outline")
        self.upd_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upd_btn.clicked.connect(self._check_updates)
        uh.addWidget(self.upd_btn)
        up.body.addLayout(uh)
        up.body.addWidget(label("同时检查「启动器自身」和「Basalt 引擎」的新版本。GitHub 直连不通时会自动切换备用镜像下载。", "cardSub", wrap=True))
        mrow = HBox(spacing=8)
        mrow.addWidget(label("更新镜像", "dim"))
        self.mirror_combo = QComboBox()
        for lbl, val in (
            ("自动（直连优先，失败自动换镜像）", "auto"),
            ("GitHub 直连", "direct"),
            ("gh-proxy.com 镜像", "gh-proxy"),
            ("ghfast.top 镜像", "ghfast"),
            ("moeyy.xyz 镜像", "moeyy"),
            ("gitmirror 镜像", "gitmirror"),
        ):
            self.mirror_combo.addItem(lbl, val)
        self.mirror_combo.currentIndexChanged.connect(self._on_mirror_changed)
        mrow.addWidget(self.mirror_combo, 1)
        up.body.addLayout(mrow)
        self.upd_versions = VBox(spacing=5)
        up.body.addLayout(self.upd_versions)
        self.upd_text = label("", "muted", wrap=True)
        up.body.addWidget(self.upd_text)
        urow = HBox(spacing=8)
        self.upd_app_btn = QPushButton("  更新启动器")
        self.upd_app_btn.setObjectName("primary")
        self.upd_app_btn.setIcon(icons.icon("download", "#ffffff", 14))
        self.upd_app_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upd_app_btn.clicked.connect(lambda: self._apply_update("app"))
        self.upd_eng_btn = QPushButton("  更新 Basalt 引擎")
        self.upd_eng_btn.setObjectName("outline")
        self.upd_eng_btn.setIcon(icons.icon("download", theme.C["text"], 14))
        self.upd_eng_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upd_eng_btn.clicked.connect(lambda: self._apply_update("basalt"))
        b_repo = QPushButton("GitHub 仓库")
        b_repo.setObjectName("ghost")
        b_repo.setCursor(Qt.CursorShape.PointingHandCursor)
        b_repo.clicked.connect(lambda: self.app.open_url("repo"))
        b_rel = QPushButton("Releases")
        b_rel.setObjectName("ghost")
        b_rel.setCursor(Qt.CursorShape.PointingHandCursor)
        b_rel.clicked.connect(lambda: self.app.open_url("releases"))
        for b in (self.upd_app_btn, self.upd_eng_btn, b_repo, b_rel):
            urow.addWidget(b)
        urow.addStretch(1)
        up.body.addLayout(urow)
        up.body.addWidget(label("Basalt Deck 2.1 · 原生桌面版（Qt 6 原生窗口，可独立 exe 运行，也支持网页版/窗口版）。与网页版共用同一个本地后端，可以同时使用。", "dim", wrap=True))
        root.addWidget(up)
        root.addStretch(1)
        self.updates = None

    # ------------------------------------------------------------------ render
    def refresh(self):
        boot = self.app.boot or {}
        inst = boot.get("install") or {}
        paths = boot.get("paths") or {}
        self.eng_tag.setText(f"v{inst.get('version', '?')}" if inst else "未找到引擎")
        self.eng_tag.set_tone("ok" if inst else "danger")
        rows = [
            ("Basalt 引擎", f"{inst.get('dir', '—')}   （{inst.get('exe', '—')}）"),
            ("模型目录", "；".join(boot.get("model_dirs") or []) or "—"),
            ("Deck 数据", paths.get("data_dir") or "—"),
            ("服务日志", paths.get("log_dir") or "—"),
            ("本地后端", f"http://127.0.0.1:{api.PORT}   （桌面端与网页版共用）"),
        ]
        while self.info_grid.count():
            item = self.info_grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        for k, v in rows:
            h = HBox(spacing=10)
            kl = label(k, "dim")
            kl.setFixedWidth(96)
            h.addWidget(kl)
            vl = label(v, "muted", selectable=True)
            vl.setWordWrap(True)
            h.addWidget(vl, 1)
            holder = QWidget()
            holder.setLayout(h)
            self.info_grid.addWidget(holder)
        settings = boot.get("settings") or {}
        if settings.get("has_key"):
            self.key_val.setText(settings.get("api_key_masked") or "已设置")
            self.key_note.setText("已启用密钥保护。重启服务后生效；客户端请求需带 Authorization: Bearer <key>。")
        else:
            self.key_val.setText("未设置（无需密钥）")
            self.key_note.setText("当前没有启用密钥，本机客户端可直接连接。")
        is_light = theme.theme_name() == "light"
        self.theme_dark.setChecked(not is_light)
        self.theme_light.setChecked(is_light)
        # ---- memory floors
        eng_draft = (self.app.draft or {}).get("engine") or {}
        vram_res = int(eng_draft.get("vram_reserve_mib", 1024) or 1024)
        ram_res = int(eng_draft.get("ram_reserve_mib", 2048) if eng_draft.get("ram_reserve_mib") is not None else 2048)
        if not self.vram_spin.hasFocus():
            self.vram_spin.setValue(max(1024, vram_res))
        if not self.ram_spin.hasFocus():
            self.ram_spin.setValue(max(0, ram_res))
        self.res_tag.setText(f"显存 {self.vram_spin.value()} MiB · 内存 {self.ram_spin.value()} MiB")
        self.res_note.setText("预留显存最少 1024 MiB（1 GB）。改完点「保存并应用」，重启 Basalt 服务后生效；建议同时跑一次「内存预检」确认还能放下。")
        # ---- updates
        settings = boot.get("settings") or {}
        sel = str(settings.get("update_mirror") or "auto")
        idx = self.mirror_combo.findData(sel)
        self.mirror_combo.blockSignals(True)
        self.mirror_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.mirror_combo.blockSignals(False)
        self._render_versions()
        if not self.upd_text.text():
            self.upd_text.setText("点「检查更新」会同时查询启动器（GitHub Releases）和 Basalt 引擎的最新版本。")

    def _render_versions(self):
        while self.upd_versions.count():
            item = self.upd_versions.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        boot = self.app.boot or {}
        inst = boot.get("install") or {}
        app_info = boot.get("app") or {}
        upd = self.updates or {}
        ua = upd.get("app") or {}
        ue = upd.get("engine") or {}
        rows = [
            ("启动器", f"v{app_info.get('version', '—')}",
             (f"最新 v{ua.get('latest')}" + (" · 可更新" if ua.get("has_update") else " · 已是最新")) if ua.get("latest") else (ua.get("error") or "未检查")),
            ("Basalt 引擎", f"v{inst.get('version', '—')}" if inst else "未找到",
             (f"最新 v{ue.get('latest')}" + (" · 可更新" if ue.get("has_update") else " · 已是最新")) if ue.get("latest") else (ue.get("error") or "未检查")),
        ]
        if upd.get("mirror_used"):
            rows.append(("本次检查来源", str(upd.get("mirror_used")), ""))
        for name, cur, latest in rows:
            h = HBox(spacing=10)
            kl = label(name, "dim")
            kl.setFixedWidth(96)
            h.addWidget(kl)
            h.addWidget(label(cur, "factVal"))
            if latest:
                h.addWidget(label(latest, "muted"))
            h.addStretch(1)
            holder = QWidget()
            holder.setLayout(h)
            self.upd_versions.addWidget(holder)

    def _on_mirror_changed(self, *_):
        val = self.mirror_combo.currentData() or "auto"
        self.upd_text.setText(f"已切换更新镜像：{self.mirror_combo.currentText()}（检查更新和下载都会优先走它，失败自动回退其它镜像）")

        def done(res):
            if isinstance(res, dict) and res.get("app"):
                self.app.boot = res
            self.updates = None
            self._render_versions()

        api.run_async(lambda: api.http_json("PUT", "/api/settings", {"settings": {"update_mirror": val}}, timeout=8),
                      done, lambda m: self.app.toast(f"保存镜像设置失败：{m}", "error"))

    def _save_reserves(self):
        draft = copy.deepcopy(self.app.draft or {})
        eng = draft.setdefault("engine", {})
        eng["vram_reserve_mib"] = max(1024, int(self.vram_spin.value()))
        eng["ram_reserve_mib"] = int(self.ram_spin.value())
        self.res_btn.setEnabled(False)
        self.res_note.setText("正在保存…")
        self.app.post_draft(draft, on_done=self._res_saved, on_fail=self._res_failed)

    def _res_saved(self, res):
        self.res_btn.setEnabled(True)
        if not res.get("ok"):
            self.res_note.setText("")
            self.app.toast(res.get("message") or "保存失败", "error")
            return
        self.app.draft = res.get("draft") or self.app.draft
        if self.app.boot is not None:
            self.app.boot["draft"] = copy.deepcopy(self.app.draft)
        eng = (self.app.draft or {}).get("engine") or {}
        self.vram_spin.setValue(int(eng.get("vram_reserve_mib") or 1024))
        self.ram_spin.setValue(int(eng.get("ram_reserve_mib") or 0))
        self.res_tag.setText(f"显存 {self.vram_spin.value()} MiB · 内存 {self.ram_spin.value()} MiB")
        state = ((self.app.status or {}).get("service") or {}).get("state", "stopped")
        if state in ("ready", "external"):
            self.res_note.setText("已保存。重启 Basalt 服务后生效（总览页点「重启」即可）。")
            self.app.toast("显存预留 / 内存保底已保存，重启服务后生效", "ok")
        else:
            self.res_note.setText("已保存，下次启动 Basalt 服务时生效。")
            self.app.toast("显存预留 / 内存保底已保存", "ok")
        if "dashboard" in self.app.pages:
            self.app.pages["dashboard"].refresh()

    def _res_failed(self, msg):
        self.res_btn.setEnabled(True)
        self.res_note.setText("")
        self.app.toast(f"保存失败：{msg}", "error")

    def _on_tray_toggle(self, checked):
        self.app.ui_state["close_to_tray"] = bool(checked)
        self.app.save_ui_state()

    def _apikey(self, action):
        def done(res):
            if not res.get("ok"):
                self.app.toast(res.get("message") or "操作失败", "error")
                return
            self.app.toast("已生成新的访问密钥" if action == "generate" else "已清除访问密钥", "ok")
            self.app.reload_bootstrap()
        api.run_async(lambda: api.http_json("POST", "/api/apikey", {"action": action}, timeout=8), done,
                      lambda m: self.app.toast(f"操作失败：{m}", "error"))

    def _copy_key(self):
        def done(res):
            key = (res or {}).get("key") or ""
            if key:
                self.app.copy_text(key, "访问密钥")
            else:
                self.app.toast("当前没有设置密钥", "warn")
        api.run_async(lambda: api.http_json("GET", "/api/key", timeout=6), done, lambda m: self.app.toast(f"读取失败：{m}", "error"))

    def _check_updates(self):
        self.upd_btn.setEnabled(False)
        self.upd_text.setText("正在检查启动器与 Basalt 引擎更新（会自动尝试可用镜像）…")

        def done(res):
            self.upd_btn.setEnabled(True)
            self.updates = res
            self._render_versions()
            if not res.get("ok"):
                self.upd_text.setText(f"检查失败：{res.get('error') or '网络不可用'}")
                return
            parts = []
            ua = res.get("app") or {}
            ue = res.get("engine") or {}
            if ua.get("has_update"):
                parts.append(f"启动器有新版本 v{ua.get('latest')}（当前 v{ua.get('installed')}）")
            if ue.get("has_update"):
                parts.append(f"Basalt 有新版本 v{ue.get('latest')}（当前 v{ue.get('installed')}）")
            if parts:
                self.upd_text.setText("发现更新：" + "；".join(parts) + "。点下方按钮即可下载更新。")
            else:
                self.upd_text.setText(f"已是最新：启动器 v{ua.get('installed') or '—'}，Basalt v{ue.get('installed') or '—'}。")

        def fail(msg):
            self.upd_btn.setEnabled(True)
            self.upd_text.setText(f"检查失败：{msg}")

        api.run_async(lambda: api.http_json("GET", "/api/updates?force=1", timeout=20), done, fail)

    def _apply_update(self, kind):
        label_txt = "启动器" if kind == "app" else "Basalt 引擎"
        self.upd_btn.setEnabled(False)
        self.upd_app_btn.setEnabled(False)
        self.upd_eng_btn.setEnabled(False)
        self.upd_text.setText(f"正在更新{label_txt}：检查版本 → 下载 → 校验，请稍候（大文件可能需要一两分钟）…")

        def done(res):
            self.upd_btn.setEnabled(True)
            self.upd_app_btn.setEnabled(True)
            self.upd_eng_btn.setEnabled(True)
            self.upd_text.setText(res.get("message") or ("更新完成" if res.get("ok") else "更新失败"))
            self.app.toast(res.get("message") or ("更新完成" if res.get("ok") else "更新失败"), "ok" if res.get("ok") else "warn", 6000)
            self.updates = None
            self._render_versions()

        def fail(msg):
            self.upd_btn.setEnabled(True)
            self.upd_app_btn.setEnabled(True)
            self.upd_eng_btn.setEnabled(True)
            self.upd_text.setText(f"更新失败：{msg}")

        api.run_async(lambda: api.http_json("POST", "/api/update/apply", {"kind": kind}, timeout=300), done, fail)
