"""总览 page: hero + speed panel + KPI cards + memory anatomy + throughput chart + queue + logs."""
import copy
import os
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QMenu, QProgressBar, QPushButton, QSizePolicy,
                               QStackedWidget, QVBoxLayout, QWidget)

import api
import icons
import theme
from theme import qc, rgba
from ui_kit import (Card, ElidedLabel, HBox, KpiCard, MemBar, Orb, Pill, Sparkline, SpeedPanel, Tag,
                    ThroughputChart, VBox, icon_button, icon_label, label)


class DashboardPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.samples = []
        self.mem_mode = "plan"
        self._last_tok_state = False
        self._build()
        self.app.poller.status.connect(self._on_status)
        self.refresh()

    # ------------------------------------------------------------------ build
    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 14)
        root.addWidget(self._build_hero())
        root.addLayout(self._build_kpis())
        root.addLayout(self._build_official_row())
        root.addLayout(self._build_mid())
        root.addLayout(self._build_bottom())

    def _build_hero(self):
        card = QFrame()
        card.setObjectName("heroCard")
        outer = VBox(card, (24, 22, 24, 14), 12)
        main = HBox(spacing=22)
        self.orb = Orb(96)
        main.addWidget(self.orb)
        # text column
        col = VBox(spacing=4)
        self.eyebrow = label("", "eyebrow")
        self.title = label("", "heroTitle")
        self.desc = label("", "heroDesc", wrap=True)
        self.desc.setMaximumWidth(520)
        col.addWidget(self.eyebrow)
        col.addWidget(self.title)
        col.addWidget(self.desc)
        self.progress_box = QWidget()
        pv = VBox(self.progress_box, (0, 4, 0, 0), 4)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(7)
        self.progress.setStyleSheet(
            f"QProgressBar {{ background:{theme.C['panel3']}; border:0; border-radius:3px; }}"
            f"QProgressBar::chunk {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #ff9a4d, stop:1 #ff5a1f); border-radius:3px; }}"
        )
        self.progress_meta = label("", "dim")
        pv.addWidget(self.progress)
        pv.addWidget(self.progress_meta)
        self.progress_box.hide()
        col.addWidget(self.progress_box)
        # error box
        self.err_box = QFrame()
        self.err_box.setObjectName("noticeDanger")
        ev = VBox(self.err_box, (12, 9, 12, 9), 2)
        self.err_title = label("", "muted")
        self.err_title.setStyleSheet(f"color:{theme.C['danger_text']}; font-weight:700;")
        self.err_detail = label("", "dim", wrap=True)
        ev.addWidget(self.err_title)
        ev.addWidget(self.err_detail)
        self.err_box.hide()
        col.addWidget(self.err_box)
        # actions
        act = HBox(spacing=9)
        self.btn_pick = QPushButton("  选择模型")
        self.btn_pick.setObjectName("outline")
        self.btn_pick.setIcon(icons.icon("cube", theme.C["text"], 14))
        self.btn_pick.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pick.setFixedHeight(40)
        self.btn_pick.clicked.connect(self._on_pick_model)
        self.btn_main = QPushButton()
        self.btn_main.setObjectName("primary")
        self.btn_main.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_main.setFixedHeight(40)
        self.btn_main.clicked.connect(self._on_main_action)
        self.btn_sub = QPushButton()
        self.btn_sub.setObjectName("outline")
        self.btn_sub.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_sub.setFixedHeight(40)
        self.btn_sub.clicked.connect(self._on_sub_action)
        self.btn_official = QPushButton("  官方看板")
        self.btn_official.setObjectName("outline")
        self.btn_official.setIcon(icons.icon("arrow-up-right", theme.C["text"], 14))
        self.btn_official.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_official.setFixedHeight(40)
        self.btn_official.clicked.connect(self.app.open_official)
        act.addWidget(self.btn_pick)
        act.addWidget(self.btn_main)
        act.addWidget(self.btn_sub)
        act.addWidget(self.btn_official)
        col.addSpacing(8)
        col.addLayout(act)
        col.addStretch(1)
        main.addLayout(col, 1)
        self.speed_panel = SpeedPanel()
        main.addWidget(self.speed_panel, 0, Qt.AlignmentFlag.AlignVCenter)
        outer.addLayout(main)
        # footer facts
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background:{rgba(theme.C['border'], theme.C['border_a'])};")
        outer.addWidget(line)
        foot = HBox(spacing=20)
        self.fact_api = label("", "code")
        copy_btn = icon_button("copy", "复制 API 地址", 13, "miniCopy")
        copy_btn.setFixedSize(24, 24)
        copy_btn.clicked.connect(lambda: self.app.copy_text(self._api_url, "API 地址"))
        self.fact_uptime = label("", "factVal")
        self.fact_cfg = label("", "factVal")
        self.fact_pid = label("", "factVal")
        foot.addWidget(label("API 地址", "factKey"))
        foot.addWidget(self.fact_api)
        foot.addWidget(copy_btn)
        foot.addSpacing(8)
        for key, w in (("运行时长", self.fact_uptime), ("配置", self.fact_cfg), ("进程 PID", self.fact_pid)):
            foot.addWidget(label(key, "factKey"))
            foot.addWidget(w)
        foot.addStretch(1)
        outer.addLayout(foot)
        self._api_url = "http://127.0.0.1:8080/v1"
        return card

    def _build_kpis(self):
        row = HBox(spacing=14)
        # speed card
        self.k_speed = KpiCard("解码速度", "zap", "ok")
        self.k_speed.spark = Sparkline(26)
        self.k_speed.body.insertWidget(2, self.k_speed.spark)
        row.addWidget(self.k_speed, 1)
        # vram
        self.k_vram = KpiCard("显存占用", "memory", "accent")
        self.k_vram.bar = MemBar(5)
        self.k_vram.bar.setFixedHeight(5)
        self.k_vram.body.insertWidget(2, self.k_vram.bar)
        row.addWidget(self.k_vram, 1)
        # ram
        self.k_ram = KpiCard("系统内存", "cpu", "info")
        self.k_ram.bar = MemBar(5)
        self.k_ram.bar.setFixedHeight(5)
        self.k_ram.body.insertWidget(2, self.k_ram.bar)
        row.addWidget(self.k_ram, 1)
        # context
        self.k_ctx = KpiCard("上下文窗口", "layers", "violet")
        self.k_ctx.mid = HBox(spacing=6)
        self.k_ctx.mid_label = label("", "dim")
        self.k_ctx.mid_right = label("", "dim")
        self.k_ctx.mid.addWidget(self.k_ctx.mid_label)
        self.k_ctx.mid.addStretch(1)
        self.k_ctx.mid.addWidget(self.k_ctx.mid_right)
        self.k_ctx.body.insertLayout(2, self.k_ctx.mid)
        self.k_ctx.sub_row2 = HBox(spacing=6)
        self.k_ctx.sub2_left = label("", "dim")
        self.k_ctx.sub2_right = label("", "dim")
        self.k_ctx.sub_row2.addWidget(self.k_ctx.sub2_left)
        self.k_ctx.sub_row2.addStretch(1)
        self.k_ctx.sub_row2.addWidget(self.k_ctx.sub2_right)
        self.k_ctx.body.insertLayout(4, self.k_ctx.sub_row2)
        row.addWidget(self.k_ctx, 1)
        return row

    def _build_official_row(self):
        row = HBox(spacing=14)
        # ---- prefill
        pf = Card("card", (18, 14, 18, 13), 8)
        ph = HBox(spacing=8)
        ph.addWidget(icon_label("gauge", tone="accent", size=16))
        ph.addWidget(label("预填充速度", "cardTitle"))
        ph.addStretch(1)
        self.pf_tag = Tag("", "plain")
        ph.addWidget(self.pf_tag)
        pf.body.addLayout(ph)
        self.pf_val = label("—", "kpiVal")
        self.pf_unit = label("tok/s", "kpiValSmall")
        vrow = HBox(spacing=5)
        vrow.addWidget(self.pf_val)
        vrow.addWidget(self.pf_unit, 0, Qt.AlignmentFlag.AlignBottom)
        vrow.addStretch(1)
        pf.body.addLayout(vrow)
        self.pf_spark = Sparkline(28)
        pf.body.addWidget(self.pf_spark)
        self.pf_sub = label("", "dim")
        pf.body.addWidget(self.pf_sub)
        row.addWidget(pf, 1)

        # ---- queue
        qc_card = Card("card", (18, 14, 18, 13), 8)
        qh = HBox(spacing=8)
        qh.addWidget(icon_label("layers", tone="accent", size=16))
        qh.addWidget(label("实时排队", "cardTitle"))
        qh.addStretch(1)
        self.q_tag = Tag("", "plain")
        qh.addWidget(self.q_tag)
        qc_card.body.addLayout(qh)
        self.q_val = label("0", "kpiVal")
        self.q_unit = label("个等待", "kpiValSmall")
        qv = HBox(spacing=5)
        qv.addWidget(self.q_val)
        qv.addWidget(self.q_unit, 0, Qt.AlignmentFlag.AlignBottom)
        qv.addStretch(1)
        qc_card.body.addLayout(qv)
        self.q_sub = label("", "dim")
        qc_card.body.addWidget(self.q_sub)
        self.q_items = label("", "muted", wrap=True)
        qc_card.body.addWidget(self.q_items)
        row.addWidget(qc_card, 1)
        return row

    def _build_mid(self):
        row = HBox(spacing=14)
        # ---- memory card
        mem = Card("card", (18, 16, 18, 14), 10)
        head = HBox(spacing=8)
        tcol = VBox(spacing=1)
        trow = HBox(spacing=8)
        trow.addWidget(icon_label("layers", tone="accent", size=16))
        trow.addWidget(label("内存解剖", "cardTitle"))
        trow.addStretch(1)
        tcol.addLayout(trow)
        self.mem_sub = label("", "cardSub")
        tcol.addWidget(self.mem_sub)
        head.addLayout(tcol, 1)
        seg = QFrame()
        seg.setObjectName("segBox")
        sl = HBox(seg, (3, 3, 3, 3), 2)
        self.btn_mem_plan = QPushButton("预检方案")
        self.btn_mem_live = QPushButton("实时显存")
        for b in (self.btn_mem_plan, self.btn_mem_live):
            b.setObjectName("segBtn")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(self._on_mem_mode)
            sl.addWidget(b)
        head.addWidget(seg, 0, Qt.AlignmentFlag.AlignTop)
        mem.body.addLayout(head)
        self.mem_stack = QStackedWidget()
        self.mem_stack.addWidget(self._build_plan_view())
        self.mem_stack.addWidget(self._build_live_view())
        mem.body.addWidget(self.mem_stack)
        self.mem_foot_left = label("", "dim")
        mem_foot = HBox(spacing=8)
        mem_foot.addWidget(self.mem_foot_left)
        mem_foot.addStretch(1)
        go_pf = QPushButton("查看完整报告")
        go_pf.setObjectName("ghost")
        go_pf.setIcon(icons.icon("arrow-up-right", theme.C["text2"], 13))
        go_pf.setCursor(Qt.CursorShape.PointingHandCursor)
        go_pf.clicked.connect(lambda: self.app.navigate("preflight"))
        mem_foot.addWidget(go_pf)
        mem.body.addLayout(mem_foot)
        row.addWidget(mem, 7)

        # ---- throughput card
        chart = Card("card", (18, 16, 18, 14), 10)
        chead = HBox(spacing=8)
        ccol = VBox(spacing=1)
        crow = HBox(spacing=8)
        crow.addWidget(icon_label("activity", tone="accent", size=16))
        crow.addWidget(label("吞吐曲线", "cardTitle"))
        crow.addStretch(1)
        ccol.addLayout(crow)
        self.chart_sub = label("", "cardSub")
        ccol.addWidget(self.chart_sub)
        chead.addLayout(ccol, 1)
        self.chart_pill = Pill("LIVE", "ok")
        self.chart_pill.setFixedHeight(28)
        chead.addWidget(self.chart_pill, 0, Qt.AlignmentFlag.AlignTop)
        chart.body.addLayout(chead)
        self.chart = ThroughputChart()
        chart.body.addWidget(self.chart, 1)
        legend = HBox(spacing=14)
        self.legend_left = label("", "dim")
        self.legend_right = label("", "dim")
        legend.addWidget(self.legend_left)
        legend.addStretch(1)
        legend.addWidget(self.legend_right)
        chart.body.addLayout(legend)
        row.addWidget(chart, 5)
        return row

    def _build_plan_view(self):
        w = QWidget()
        v = VBox(w, (0, 2, 0, 0), 8)
        self.plan_empty = label("还没有做过内存预检。去「内存预检」跑一次，这里就会显示每一 GB 显存和内存的去向。", "muted", wrap=True)
        v.addWidget(self.plan_empty)
        self.plan_body = QWidget()
        pv = VBox(self.plan_body, (0, 0, 0, 0), 8)
        self.plan_bar = MemBar(14)
        pv.addWidget(self.plan_bar)
        self.plan_legend = QGridLayout()
        self.plan_legend.setHorizontalSpacing(18)
        self.plan_legend.setVerticalSpacing(6)
        pv.addLayout(self.plan_legend)
        self.plan_note = label("", "muted", wrap=True)
        pv.addWidget(self.plan_note)
        v.addWidget(self.plan_body)
        v.addStretch(1)
        return w

    def _build_live_view(self):
        w = QWidget()
        v = VBox(w, (0, 2, 0, 0), 8)
        self.live_head = label("", "muted")
        v.addWidget(self.live_head)
        self.live_bar = MemBar(14)
        v.addWidget(self.live_bar)
        self.live_legend = QGridLayout()
        self.live_legend.setHorizontalSpacing(18)
        self.live_legend.setVerticalSpacing(6)
        v.addLayout(self.live_legend)
        v.addStretch(1)
        return w

    def _build_bottom(self):
        row = HBox(spacing=14)
        # queue
        q = Card("card", (18, 16, 18, 14), 8)
        qh = HBox(spacing=8)
        qh.addWidget(icon_label("cube", tone="accent", size=16))
        qh.addWidget(label("模型队列", "cardTitle"))
        qh.addStretch(1)
        mg = QPushButton("管理模型")
        mg.setObjectName("ghost")
        mg.setIcon(icons.icon("arrow-up-right", theme.C["text2"], 13))
        mg.setCursor(Qt.CursorShape.PointingHandCursor)
        mg.clicked.connect(lambda: self.app.navigate("models"))
        qh.addWidget(mg)
        q.body.addLayout(qh)
        self.queue_box = VBox(spacing=7)
        q.body.addLayout(self.queue_box)
        row.addWidget(q, 7)
        # logs
        lg = Card("card", (18, 16, 18, 14), 8)
        lh = HBox(spacing=8)
        lh.addWidget(icon_label("terminal", tone="accent", size=16))
        lh.addWidget(label("最近日志", "cardTitle"))
        lh.addStretch(1)
        more = QPushButton("全部日志")
        more.setObjectName("ghost")
        more.setIcon(icons.icon("arrow-up-right", theme.C["text2"], 13))
        more.setCursor(Qt.CursorShape.PointingHandCursor)
        more.clicked.connect(lambda: self.app.navigate("logs"))
        lh.addWidget(more)
        lg.body.addLayout(lh)
        self.log_box = VBox(spacing=5)
        lg.body.addLayout(self.log_box)
        row.addWidget(lg, 5)
        return row

    # ------------------------------------------------------------------ actions
    def _on_mem_mode(self):
        self.mem_mode = "plan" if self.sender() is self.btn_mem_plan else "live"
        self._render_memory()

    def _start_alias(self):
        """启动服务时默认直接部署的模型别名（draft.start_model，回退到第一个模型）。"""
        draft = self.app.draft or {}
        entries = draft.get("models") or []
        if not entries:
            return ""
        want = str(draft.get("start_model") or "")
        hit = next((m for m in entries if str(m.get("alias") or "") == want), None)
        return str((hit or entries[0]).get("alias") or "")

    def _alias_for_model(self, name):
        """把服务返回的模型名（别名 / 文件名 / 外部 id）对回草稿里的别名。"""
        entries = (self.app.draft or {}).get("models") or []
        low = str(name or "").strip().lower()
        if not low:
            return ""
        for m in entries:
            if str(m.get("alias") or "").lower() == low:
                return str(m.get("alias") or "")
        for m in entries:
            stem = os.path.basename(str(m.get("model") or "")).lower()
            if stem.endswith(".basalt"):
                stem = stem[:-7]
            if stem and stem == low:
                return str(m.get("alias") or "")
        for m in entries:
            a = str(m.get("alias") or "").lower()
            if a and a in low:
                return str(m.get("alias") or "")
        return ""

    def _on_pick_model(self):
        draft = self.app.draft or {}
        entries = draft.get("models") or []
        if not entries:
            self.app.toast("还没有配置模型，先到「模型与预设」添加", "warn")
            return
        state = ((self.app.status or {}).get("service") or {}).get("state", "stopped")
        op = state in ("ready", "external")
        raw_loaded = str(((self.app.status or {}).get("service") or {}).get("model") or "")
        loaded = self._alias_for_model(raw_loaded) or raw_loaded
        start_alias = self._start_alias()
        menu = QMenu(self)
        for m in entries:
            alias = str(m.get("alias") or "")
            if not alias:
                continue
            marks = []
            if alias == (loaded if op else start_alias):
                marks.append("当前" if op else "将部署")
            text = f"{alias}   · {str(m.get('kv') or '').upper()} · {api.fmt_ctx(m.get('max_context'))}"
            if marks:
                text += f"   [{marks[0]}]"
            act = menu.addAction(text)
            act.setEnabled(not (op and alias == loaded))
            act.triggered.connect(lambda _=False, a=alias: self._pick_model(a))
        menu.exec(self.btn_pick.mapToGlobal(self.btn_pick.rect().bottomLeft()))

    def _pick_model(self, alias):
        state = ((self.app.status or {}).get("service") or {}).get("state", "stopped")
        if state in ("ready", "external"):
            raw_loaded = str(((self.app.status or {}).get("service") or {}).get("model") or "")
            loaded = self._alias_for_model(raw_loaded) or raw_loaded
            if alias == loaded:
                return
            self.app.toast(f"正在切换到 {alias}，模型加载期间请求会排队等待…", "info", 2600)
            self.app.control("load", alias)
        else:
            draft = copy.deepcopy(self.app.draft or {})
            draft["start_model"] = alias
            self.app.draft = copy.deepcopy(draft)
            self.refresh()

            def _saved(_r):
                self.app.on_draft_changed()
                self.app.toast(f"已选择 {alias}，点「启动此模型」即可直接部署", "ok", 2400)

            self.app.post_draft(draft, on_done=_saved,
                                on_fail=lambda m: self.app.toast(f"保存失败：{m}", "error"))

    def _on_main_action(self):
        state = ((self.app.status or {}).get("service") or {}).get("state", "stopped")
        if state in ("stopped", "error"):
            self.app.start_service(self._start_alias() or None)
        elif state in ("ready", "external"):
            self.app.stop_service()
        elif state in ("starting", "loading"):
            self.app.navigate("logs")

    def _on_sub_action(self):
        state = ((self.app.status or {}).get("service") or {}).get("state", "stopped")
        if state in ("stopped", "error"):
            self.app.navigate("preflight")
        elif state in ("ready", "external"):
            self.app.restart_service()
        else:
            self.app.navigate("logs")

    # ------------------------------------------------------------------ status
    def _on_status(self, st):
        svc = st.get("service") or {}
        live = st.get("live") or {}
        tok = float(live.get("tok_s") or 0)
        if tok > 0.05:
            gpu = ((st.get("hardware") or {}).get("gpus") or [{}])[0]
            self.samples.append({"t": time.time(), "tok": tok, "used": gpu.get("mem_used_mib") or 0})
            if len(self.samples) > 80:
                self.samples = self.samples[-80:]
        # remember speed when online
        sp = api.compute_speed(st, self.app.speed_memory)
        if sp.get("online") and sp.get("last"):
            self.app.speed_memory = {"last": sp["last"], "avg": sp.get("avg"), "best": sp.get("best"), "count": sp.get("count"), "savedAt": time.time()}
            self.app.save_ui_state()
        if self.isVisible():
            self.refresh()

    # ------------------------------------------------------------------ render
    def refresh(self):
        st = self.app.status or {}
        svc = st.get("service") or {}
        live = st.get("live") or {}
        hw = st.get("hardware") or {}
        gpu = (hw.get("gpus") or [{}])[0]
        ram = hw.get("ram") or {}
        state = svc.get("state", "stopped")
        meta = api.STATE_META.get(state, api.STATE_META["stopped"])
        draft = self.app.draft or {}
        entries = draft.get("models") or []
        entry = entries[self.app.active_idx] if 0 <= self.app.active_idx < len(entries) else (entries[0] if entries else None)
        start_alias = self._start_alias()
        raw_model = str(svc.get("model") or "")
        alias = (self._alias_for_model(raw_model) or raw_model) if raw_model else (start_alias or (entry or {}).get("alias") or "—")
        op = state in ("ready", "external")
        busy = state in ("starting", "loading", "stopping")

        # ---- hero
        inst = (self.app.boot or {}).get("install") or {}
        self.orb.set_state(meta["tone"], meta["icon"])
        self.eyebrow.setText(f"BASALT {('v' + inst.get('version', '')) if inst else ''} · {alias if op else 'LOCAL INFERENCE'}")
        pct = svc.get("percent")
        self.title.setText(f"{meta['label']} {round(float(pct))}%" if state == "loading" and pct is not None else meta["label"])
        if op:
            self.desc.setText(f"{alias} 已加载，随时可以对话或接入客户端。")
        elif state == "loading":
            self.desc.setText(f"正在把权重搬进显存和内存，已完成 {round(float(pct))}%。" if pct is not None else "正在加载模型权重，请稍候…")
        elif state in ("stopped", "error") and len(entries) > 1 and start_alias:
            self.desc.setText(f"已选择 {start_alias}，点「启动此模型」会直接部署它，不会再先加载别的模型。")
        else:
            self.desc.setText(meta["sub"])
        if state == "loading":
            self.progress_box.show()
            self.progress.setValue(int(pct) if pct is not None else 12)
            ram_used = (ram.get("used_mib") or 0) / 1024 if ram.get("used_mib") else None
            self.progress_meta.setText(f"{'加载进度 ' + str(round(float(pct))) + '%' if pct is not None else '准备加载…'}    显存 {api.fmt_gb_mib(gpu.get('mem_used_mib'))} · 内存 {ram_used:.1f} GB" if ram_used else "准备加载…")
        else:
            self.progress_box.hide()
        if state == "error" and (svc.get("message") or svc.get("detail")):
            self.err_box.show()
            self.err_title.setText(svc.get("message") or "启动失败")
            self.err_detail.setText(svc.get("detail") or "展开「服务日志」可以看到完整输出。")
        else:
            self.err_box.hide()
        # buttons
        self.btn_main.setEnabled(True)
        if state in ("stopped", "error"):
            self.btn_main.setText("  重新启动" if state == "error" else ("  启动此模型" if len(entries) > 1 else "  启动服务"))
            self.btn_main.setIcon(icons.icon("play", "#ffffff", 15))
            self._set_btn_style(self.btn_main, "primary")
            self.btn_sub.setText("  先跑内存预检")
            self.btn_sub.setIcon(icons.icon("gauge", theme.C["text"], 15))
            self.btn_sub.show()
        elif busy:
            self.btn_main.setText("  模型加载中" if state == "loading" else ("  正在停止" if state == "stopping" else "  正在启动"))
            self.btn_main.setIcon(icons.icon("refresh", theme.C["text3"], 15))
            self._set_btn_style(self.btn_main, "outline")
            self.btn_main.setEnabled(False)
            self.btn_sub.setText("  查看加载日志")
            self.btn_sub.setIcon(icons.icon("terminal", theme.C["text"], 15))
            self.btn_sub.show()
        else:
            self.btn_main.setText("  停止服务")
            self.btn_main.setIcon(icons.icon("square", theme.C["danger_text"], 14))
            self._set_btn_style(self.btn_main, "danger")
            self.btn_sub.setText("  重启")
            self.btn_sub.setIcon(icons.icon("refresh", theme.C["text"], 15))
            self.btn_sub.show()
        # model picker button
        if len(entries) > 1:
            self.btn_pick.show()
            if op:
                self.btn_pick.setText(f"  切换模型：{alias}")
                self.btn_pick.setEnabled(True)
            else:
                self.btn_pick.setText(f"  将部署：{start_alias}")
                self.btn_pick.setEnabled(not busy)
        else:
            self.btn_pick.hide()
        # facts
        self._api_url = (svc.get("base_url") or "http://127.0.0.1:8080") + "/v1"
        self.fact_api.setText(self._api_url)
        self.fact_uptime.setText(api.fmt_duration(svc.get("uptime_s")) if op else "—")
        self.fact_cfg.setText("外部服务" if state == "external" else "Deck 托管")
        self.fact_pid.setText(str(svc.get("pid") or "—"))
        self.fact_pid.setVisible(bool(svc.get("pid")))
        # speed
        sp = api.compute_speed(st, self.app.speed_memory)
        self.speed_panel.set_speed(sp, live.get("generated") or 0)

        # ---- kpis
        self._render_kpis(st, sp, gpu, ram, entry, alias, live, op)
        self._render_official(live, op)
        # ---- memory & chart
        self._render_memory()
        self._render_chart(st, live, op)
        self._render_queue(st)
        self._render_logs(svc)

    def _set_btn_style(self, btn, obj):
        btn.setObjectName(obj)
        btn.style().unpolish(btn)
        btn.style().polish(btn)

    def _render_kpis(self, st, sp, gpu, ram, entry, alias, live, op):
        # speed card
        live_on = sp.get("generating")
        k = self.k_speed
        if live_on:
            k.value.setText(str(round(sp["live_tok"])))
            k.value_small.setText("tok/s")
            k.set_tag("实时", "ok")
            k.setStyleSheet(f"QFrame#card {{ border:1px solid {rgba(theme.C['ok'], 0.34)}; background:{theme.C['panel']}; border-radius:16px; }}")
            k.value.setStyleSheet(f"color:{theme.C['ok_text']};")
        else:
            k.setStyleSheet("")
            k.value.setStyleSheet("")
            if sp.get("last"):
                k.value.setText(str(round(sp["last"]["tok_s"])))
                k.value_small.setText("tok/s")
                k.set_tag("历史" if sp.get("from_memory") else "上次", "accent")
            elif sp.get("avg"):
                k.value.setText(str(round(sp["avg"])))
                k.value_small.setText("tok/s")
                k.set_tag("平均", "accent")
            else:
                k.value.setText("—")
                k.value_small.setText("暂无记录")
                k.set_tag("", "plain")
        series = api.chart_series(st, self.samples)
        k.spark.set_values(series["vals"][-40:] if len(series["vals"]) >= 2 else [])
        if live_on:
            k.sub_left.setText(f"上次 {round(sp['last']['tok_s'])}" if sp.get("last") else "本次生成中")
        elif sp.get("last"):
            k.sub_left.setText(f"{int(sp['last'].get('tokens') or 0):,} tokens" if sp["last"].get("tokens") else "已完成")
        else:
            k.sub_left.setText("去对话一次")
        k.sub_right.setText(f"平均 {round(sp['avg'])}" if sp.get("avg") else ("" if live_on else "暂无统计"))
        tip = []
        if sp.get("avg"):
            tip.append(f"平均 {round(sp['avg'])} tok/s")
        if sp.get("best"):
            tip.append(f"最佳 {round(sp['best'])} tok/s")
        if sp.get("count"):
            tip.append(f"共 {int(sp['count']):,} 次")
        k.setToolTip(" · ".join(tip) or "解码速度统计")

        # vram
        total_mib = float(gpu.get("mem_total_mib") or 0)
        used_mib = float(gpu.get("mem_used_mib") or 0)
        pct = max(0.0, min(100.0, used_mib / total_mib * 100)) if total_mib else 0.0
        self.k_vram.value.setText(api.fmt_gb_mib(used_mib) if total_mib else "—")
        self.k_vram.value_small.setText(f"/ {api.fmt_gb_mib(total_mib)}" if total_mib else "")
        bar_col = qc("accent") if pct <= 92 else qc("danger")
        self.k_vram.bar.set_segments([(pct / 100.0, bar_col), (1 - pct / 100.0, qc("panel3"))])
        self.k_vram.sub_left.setText(api.short_gpu(gpu.get("name")))
        self.k_vram.sub_right.setText(f"{round(pct)}%")

        # ram
        rtot = float(ram.get("total_mib") or 0)
        rused = float(ram.get("used_mib") or 0)
        rpct = max(0.0, min(100.0, rused / rtot * 100)) if rtot else 0.0
        self.k_ram.value.setText(f"{rused / 1024:.1f}" if rtot else "—")
        self.k_ram.value_small.setText(f"/ {rtot / 1024:.1f} GB" if rtot else "")
        self.k_ram.bar.set_segments([(rpct / 100.0, qc("info")), (1 - rpct / 100.0, qc("panel3"))])
        self.k_ram.sub_left.setText(f"可用 {float(ram.get('available_mib') or 0) / 1024:.1f} GB" if rtot else "")
        self.k_ram.sub_right.setText(f"{round(rpct)}%")

        # context
        ctx = int((entry or {}).get("max_context") or 0)
        kv = (entry or {}).get("kv") or ""
        self.k_ctx.value.setText(api.fmt_ctx(ctx) if entry else "—")
        self.k_ctx.value_small.setText(kv.upper() if kv else "")
        self.k_ctx.mid_label.setText(alias)
        slots = (live.get("slots") or {}).get("total") or (entry or {}).get("max_running") or 0
        self.k_ctx.mid_right.setText(f"并发 {slots}" if slots else "单会话")
        used_tokens = ((live.get("kv") or {}).get("used_tokens") or 0)
        self.k_ctx.sub2_left.setText(f"KV 已用 {api.fmt_ctx(used_tokens)}")
        pool = (entry or {}).get("kv_pool")
        self.k_ctx.sub2_right.setText("整段预占" if pool == "full" else ("弹性增长" if entry else ""))
        self.k_ctx.sub_wrap.hide()

    def _render_official(self, live, op):
        # prefill
        pf_live = float(live.get("prefill_tok_s") or 0)
        pf_last = float(live.get("prefill_tok_s_last") or 0)
        bp = ((live.get("best") or {}).get("prefill") or {})
        generating = op and live.get("state") == "generating"
        if op and pf_live > 0:
            self.pf_val.setText(f"{pf_live:,.0f}" if pf_live >= 1000 else f"{pf_live:.0f}")
            self.pf_tag.setText("最近平均")
            self.pf_tag.set_tone("accent")
        elif op and pf_last > 0:
            self.pf_val.setText(f"{pf_last:,.0f}" if pf_last >= 1000 else f"{pf_last:.0f}")
            self.pf_tag.setText("上次")
            self.pf_tag.set_tone("accent")
        else:
            self.pf_val.setText("—")
            self.pf_tag.setText("暂无")
            self.pf_tag.set_tone("plain")
        hist = (live.get("history") or {}).get("prefill_tok_s_mean") or []
        self.pf_spark.set_values([float(x or 0) for x in hist[-40:]] if len(hist) >= 2 else [])
        bits = []
        if pf_last > 0:
            bits.append(f"上次 {pf_last:,.0f} tok/s")
        if bp.get("tok_s"):
            bits.append(f"最佳 {float(bp['tok_s']):,.0f} tok/s")
        if bp.get("read_tokens"):
            bits.append(f"读入 {int(bp['read_tokens']):,} tokens")
        self.pf_sub.setText(" · ".join(bits) or ("请求进来时实时显示 prompt 处理速度" if op else "服务就绪后显示"))
        # queue
        queued = int(live.get("queued") or 0)
        slots = live.get("slots") or {}
        qdepth = int(slots.get("queue_depth") or queued or 0)
        active = int(slots.get("active") or 0)
        total = int(slots.get("total") or 0)
        self.q_val.setText(str(queued))
        if queued > 0:
            self.q_tag.setText("排队中")
            self.q_tag.set_tone("warn")
        elif generating:
            self.q_tag.setText("运行中")
            self.q_tag.set_tone("ok")
        elif op:
            self.q_tag.setText("空闲")
            self.q_tag.set_tone("plain")
        else:
            self.q_tag.setText("离线")
            self.q_tag.set_tone("plain")
        pre = int(live.get("preempted") or 0)
        self.q_sub.setText(
            (f"运行中 {active} / {total} 槽位" if total else "尚未加载槽位")
            + f" · 队列深度 {qdepth}" + (f" · 抢占 {pre} 次" if pre else "")
        )
        queue = live.get("queue") or []
        if queue:
            lines = []
            for i, q in enumerate(queue[:2]):
                waited = q.get("waited_s")
                lines.append(f"#{i + 1} {q.get('api') or q.get('path') or '请求'} · {q.get('model') or '—'} · {int(q.get('prompt_tokens') or 0):,} tokens"
                             + (f" · 已等 {float(waited):.1f}s" if waited is not None else ""))
            more = f" 等 {len(queue)} 个" if len(queue) > 2 else ""
            self.q_items.setText("；".join(lines) + more)
        else:
            self.q_items.setText("当前没有等待中的请求" if op else "启动服务后实时显示排队情况")

    def _render_memory(self):
        st = self.app.status or {}
        pf = self.app.preflight
        self.btn_mem_plan.setChecked(self.mem_mode == "plan")
        self.btn_mem_live.setChecked(self.mem_mode == "live")
        if self.mem_mode == "plan":
            self.mem_sub.setText("预检方案 · 每一 GB 显存和内存的去向一目了然")
            self.mem_stack.setCurrentIndex(0)
        else:
            self.mem_sub.setText("实时显存 · 来自 Basalt 服务与显卡驱动")
            self.mem_stack.setCurrentIndex(1)
        # ---- plan
        mem = ((pf or {}).get("plan") or {}).get("memory") if pf else None
        card0 = ((mem or {}).get("cards") or [None])[0] if mem else None
        if mem and card0:
            self.plan_empty.hide()
            self.plan_body.show()
            c = theme.C
            weights = float(card0.get("weights") or 0)
            kvb = float((card0.get("kv") or {}).get("bytes") or 0)
            runtime = float(card0.get("runtime") or 0) + float(card0.get("workspace") or 0)
            experts = float((card0.get("experts") or {}).get("bytes") or 0)
            total = float(card0.get("total") or 0)
            used = float(card0.get("used") or 0)
            free = max(0.0, total - used)
            denom = max(1.0, total)
            segs = [(weights / denom, qc("#5b8def")), (kvb / denom, qc("#a78bfa")), (runtime / denom, qc("#48b7c9")), (experts / denom, qc("#ff8a3d")), (free / denom, qc("text3", 0.16))]
            self.plan_bar.set_segments(segs)
            self._clear_grid(self.plan_legend)
            items = [
                ("#5b8def", "权重", api.fmt_gb_bytes(weights)),
                ("#a78bfa", "KV 缓存", api.fmt_gb_bytes(kvb)),
                ("#48b7c9", "运行缓冲", api.fmt_gb_bytes(runtime)),
                ("#ff8a3d", "显存专家", api.fmt_gb_bytes(experts)),
                ("#6f7a89", "空闲显存", api.fmt_gb_bytes(free)),
                ("#38bdf8", "GPU 总显存", api.fmt_gb_bytes(total)),
            ]
            for i, (col, name, val) in enumerate(items):
                cell = HBox(spacing=6)
                sw = QLabel()
                sw.setFixedSize(9, 9)
                sw.setStyleSheet(f"background:{col}; border-radius:3px;")
                cell.addWidget(sw)
                cell.addWidget(label(name, "dim"))
                cell.addWidget(label(val, "factVal"))
                cell.addStretch(1)
                holder = QWidget()
                holder.setLayout(cell)
                self.plan_legend.addWidget(holder, i // 3, i % 3)
            host = mem.get("host") or {}
            notes = []
            if host.get("experts"):
                notes.append(f"{int(host['experts']):,} 个专家驻留内存，约 {api.fmt_gb_bytes(host.get('expert_bytes'))}（{('PLE ' + str(host.get('ple_mode'))) if host.get('ple_mode') else '内存调度'}）")
            notes.append(f"当前 KV {mem.get('kv', '—')} · 上下文 {api.fmt_ctx(mem.get('context'))} · 结论：{api.verdict_label(mem.get('verdict'))}")
            self.plan_note.setText("；".join(notes))
            ts = (pf or {}).get("time_text") or ""
            self.mem_foot_left.setText(f"预检于 {ts}" if ts else "预检方案已保存")
        else:
            self.plan_empty.show()
            self.plan_body.hide()
            self.mem_foot_left.setText("尚未预检")
        # ---- live
        gpu = ((st.get("hardware") or {}).get("gpus") or [{}])[0]
        total_mib = float(gpu.get("mem_total_mib") or 0)
        used_mib = float(gpu.get("mem_used_mib") or 0)
        free_mib = max(0.0, total_mib - used_mib)
        self.live_head.setText(f"实时显存 · {api.short_gpu(gpu.get('name'))}   已用 {api.fmt_gb_mib(used_mib)} / {api.fmt_gb_mib(total_mib)}")
        if total_mib:
            self.live_bar.set_segments([(used_mib / total_mib, qc("accent")), (free_mib / total_mib, qc("text3", 0.16))])
        self._clear_grid(self.live_legend)
        items = [
            ("#ff7a2f", "已用显存", api.fmt_gb_mib(used_mib)),
            ("#6f7a89", "空闲显存", api.fmt_gb_mib(free_mib)),
            ("#5b8def", "GPU 利用率", f"{round(float(gpu.get('util_pct') or 0))}%"),
            ("#a78bfa", "温度 / 功耗", f"{gpu.get('temp_c') or 0}°C · {round(float(gpu.get('power_w') or 0))}W"),
        ]
        for i, (col, name, val) in enumerate(items):
            cell = HBox(spacing=6)
            sw = QLabel()
            sw.setFixedSize(9, 9)
            sw.setStyleSheet(f"background:{col}; border-radius:3px;")
            cell.addWidget(sw)
            cell.addWidget(label(name, "dim"))
            cell.addWidget(label(val, "factVal"))
            cell.addStretch(1)
            holder = QWidget()
            holder.setLayout(cell)
            self.live_legend.addWidget(holder, i // 2, i % 2)

    def _clear_grid(self, grid):
        while grid.count():
            item = grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _render_chart(self, st, live, op):
        series = api.chart_series(st, self.samples)
        self.chart.set_series(series)
        self.chart_pill.set_state("LIVE" if op else "OFFLINE", "ok" if op else "idle")
        total = int(((live.get("totals") or {}).get("requests")) or 0)
        tok = float(live.get("tok_s") or 0)
        if tok > 0.05:
            line = f"正在生成 {round(tok)} tok/s"
        else:
            ls = live.get("state") or "offline"
            line = "空闲待命" if (op and ls == "idle") else (ls if op else "离线")
        self.chart_sub.setText(f"{line} · 累计 {total:,} 次请求")
        if series["mode"] == "history":
            self.legend_left.setText("每次请求的解码速度 tok/s")
            self.legend_right.setText(f"来自最近 {len(series['vals'])} 次请求 · 对话时切换为实时采样")
        else:
            self.legend_left.setText("生成速度 tok/s")
            self.legend_right.setText("每 1.5 秒采样一次")

    def _render_queue(self, st):
        while self.queue_box.count():
            item = self.queue_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        models = st.get("models") or []
        state = str(((st.get("service") or {}).get("state") or "stopped"))
        op = state in ("ready", "external")
        if not models and not op:
            # 服务未启动：直接列出已配置的模型，每个都能一键启动（选哪个就部署哪个）
            draft = self.app.draft or {}
            entries = draft.get("models") or []
            if not entries:
                self.queue_box.addWidget(label("还没有配置模型。到「模型与预设」添加一个模型后，这里可以直接选一个启动。", "muted", wrap=True))
                return
            start_alias = self._start_alias()
            for m in entries[:8]:
                row = QFrame()
                row.setObjectName("innerBox")
                h = HBox(row, (11, 8, 11, 8), 9)
                h.addWidget(icon_label("cube", tone="accent", size=15))
                col = VBox(spacing=0)
                alias = str(m.get("alias") or "model")
                col.addWidget(label(alias, "factVal"))
                sub = [f"KV {str(m.get('kv') or '').upper()}", f"上下文 {api.fmt_ctx(m.get('max_context'))}"]
                if m.get("vision") and m.get("vision") != "off":
                    sub.append("视觉")
                col.addWidget(label(" · ".join(sub), "dim"))
                h.addLayout(col, 1)
                if alias == start_alias:
                    h.addWidget(Tag("将部署", "accent"))
                btn = QPushButton("启动此模型")
                btn.setObjectName("pillBtn")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet("padding:4px 10px; font-size:11px;")
                btn.clicked.connect(lambda _=False, a=alias: self.app.start_service(a))
                h.addWidget(btn)
                self.queue_box.addWidget(row)
            self.queue_box.addWidget(label("点某个模型上的「启动此模型」会直接加载它，不会先加载别的模型再切换。", "dim", wrap=True))
            return
        if not models:
            self.queue_box.addWidget(label("还没有已加载的模型。启动服务后这里会显示模型队列。", "muted", wrap=True))
            return
        for m in models[:6]:
            row = QFrame()
            row.setObjectName("innerBox")
            h = HBox(row, (11, 8, 11, 8), 9)
            name = m.get("id") or "model"
            h.addWidget(icon_label("cube", tone="accent", size=15))
            col = VBox(spacing=0)
            col.addWidget(label(name, "factVal"))
            sub = []
            if m.get("context_length"):
                sub.append(f"上下文 {api.fmt_ctx(m.get('context_length'))}")
            b = m.get("basalt") or {}
            if b.get("kv"):
                sub.append(f"KV {str(b.get('kv')).upper()}")
            if b.get("slots"):
                sub.append(f"并发 {b.get('slots')}")
            col.addWidget(label(" · ".join(sub) or "已加载", "dim"))
            h.addLayout(col, 1)
            raw_st = str(m.get("status") or "").lower()
            if m.get("asleep"):
                h.addWidget(Tag("休眠中", "info"))
                acts = [("wake", "唤醒")]
            else:
                st_map = {
                    "loaded": ("已加载", "ok"), "unloaded": ("未加载", "plain"), "loading": ("加载中", "warn"),
                    "starting": ("加载中", "warn"), "error": ("错误", "danger"), "asleep": ("休眠中", "info"),
                }
                st_txt, st_tone = st_map.get(raw_st, (raw_st or "未知", "plain"))
                h.addWidget(Tag(st_txt, st_tone))
                if raw_st == "loaded":
                    acts = [("unload", "卸载"), ("sleep", "休眠")]
                else:
                    acts = [("load", "切换至此")]
            for act, text in acts:
                btn = QPushButton(text)
                btn.setObjectName("pillBtn")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet("padding:4px 9px; font-size:11px;")
                btn.clicked.connect(lambda _=False, a=act, mm=name: self.app.control(a, mm))
                h.addWidget(btn)
            self.queue_box.addWidget(row)

    def _render_logs(self, svc):
        while self.log_box.count():
            item = self.log_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        logs = svc.get("recent_logs") or []
        if not logs:
            self.log_box.addWidget(label("还没有日志。启动服务后，这里会滚动显示最新动态。", "muted", wrap=True))
            return
        for l in logs[-6:]:
            row = HBox(spacing=7)
            ts = label(api.fmt_clock(l.get("t")), "mono")
            row.addWidget(ts, 0, Qt.AlignmentFlag.AlignVCenter)
            lvl = l.get("level") or "info"
            col = {"error": theme.C["danger"], "warn": theme.C["warn"], "ok": theme.C["ok"]}.get(lvl, theme.C["text2"])
            txt = ElidedLabel(str(l.get("text") or ""))
            txt.setStyleSheet(f"color:{col}; font-size:11.5px;")
            row.addWidget(txt, 1, Qt.AlignmentFlag.AlignVCenter)
            holder = QWidget()
            holder.setLayout(row)
            holder.setFixedHeight(22)
            self.log_box.addWidget(holder)
        self.log_box.addStretch(1)
