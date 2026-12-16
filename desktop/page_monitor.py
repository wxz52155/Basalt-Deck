"""官方看板 page: prefill speed, request log with details, live queue, experts map, open official dashboard."""
import json
import time

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QTextBrowser, QVBoxLayout, QWidget)

import api
import icons
import theme
from theme import qc, rgba
from ui_kit import (Card, ElidedLabel, HBox, KpiCard, MemBar, Pill, Sparkline, Tag, VBox, icon_label, label)

FINISH_LABEL = {
    "completed": ("完成", "ok"), "stop": ("完成", "ok"), "length": ("截断", "warn"),
    "cancel": ("取消", "plain"), "cancelled": ("取消", "plain"), "error": ("错误", "danger"),
    "tool_calls": ("工具", "info"), "tool_call": ("工具", "info"),
}


def _fmt_s(v, digits=1):
    try:
        v = float(v)
    except Exception:
        return "—"
    if v <= 0:
        return "—"
    if v >= 1000:
        return f"{v:,.0f}"
    return f"{v:.{digits}f}"


def _fmt_sec(v, digits=2):
    try:
        v = float(v)
    except Exception:
        return "—"
    if v <= 0:
        return "—"
    return f"{v:.{digits}f}s"


class ExpertStrip(QWidget):
    """576-bin expert activity heat strip from the official experts_map."""

    def __init__(self, height=52):
        super().__init__()
        self.values = []
        self.recent = []
        self.setFixedHeight(height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_data(self, tier, recent):
        self.values = [int(x or 0) for x in (tier or [])]
        self.recent = [float(x or 0) for x in (recent or [])]
        self.update()

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        cols = 64
        n = max(len(self.values), cols)
        rows = max(1, (n + cols - 1) // cols)
        gap = 2.0
        cw = (w - gap * (cols - 1)) / cols
        ch = (h - gap * (rows - 1)) / rows
        c = theme.C
        base = QColor(c["panel3"])
        hot = QColor(c["accent"])
        mid = QColor(c["accent"])
        mid.setAlpha(120)
        rec = QColor(c["ok"])
        max_rv = max([rv for rv in self.recent] + [1e-9])
        for i in range(n):
            r, col = divmod(i, cols)
            x = col * (cw + gap)
            y = r * (ch + gap)
            v = self.values[i] if i < len(self.values) else 0
            rv = self.recent[i] if i < len(self.recent) else 0
            color = base
            if v >= 2:
                color = hot
            elif v == 1:
                color = mid
            if rv > 0:
                # recent 是衰减后的路由热度，按相对强度给绿色透明度，避免所有格子都亮绿
                color = QColor(rec)
                color.setAlpha(int(255 * min(1.0, 0.22 + 0.78 * (rv / max_rv))))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawRoundedRect(QRectF(x, y, max(1.5, cw), max(1.5, ch)), 1.6, 1.6)
        p.end()


class MonitorPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.monitor = {"requests": [], "in_flight": 0, "capacity": 0}
        self._mon_busy = False
        self._mon_at = 0.0
        self._build()
        self.refresh(force_monitor=True)

    # ------------------------------------------------------------------ build
    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 14)
        root.addWidget(self._build_head())
        root.addLayout(self._build_kpis())
        root.addLayout(self._build_mid())
        root.addWidget(self._build_requests())
        root.addStretch(1)

    def _build_head(self):
        card = QFrame()
        card.setObjectName("heroCard")
        outer = HBox(card, (22, 18, 22, 18), 14)
        col = VBox(spacing=3)
        row = HBox(spacing=8)
        row.addWidget(icon_label("monitor", tone="accent", size=18))
        row.addWidget(label("官方看板 · 实时监控", "heroTitle"))
        row.addStretch(1)
        self.live_pill = Pill("OFFLINE", "idle")
        row.addWidget(self.live_pill)
        col.addLayout(row)
        self.sub = label("集成 Basalt 自带 stats page 的核心数据：预填充速度、请求详情、实时排队与专家分布。", "heroDesc", wrap=True)
        col.addWidget(self.sub)
        outer.addLayout(col, 1)
        btn_col = VBox(spacing=8)
        self.btn_official = QPushButton("  打开官方看板")
        self.btn_official.setObjectName("primary")
        self.btn_official.setIcon(icons.icon("arrow-up-right", "#ffffff", 15))
        self.btn_official.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_official.setFixedHeight(38)
        self.btn_official.setMinimumWidth(160)
        self.btn_official.clicked.connect(self.app.open_official)
        self.btn_refresh = QPushButton("  刷新请求记录")
        self.btn_refresh.setObjectName("outline")
        self.btn_refresh.setIcon(icons.icon("refresh", theme.C["text"], 14))
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refresh.setFixedHeight(36)
        self.btn_refresh.clicked.connect(lambda: self.refresh(force_monitor=True))
        btn_col.addWidget(self.btn_official)
        btn_col.addWidget(self.btn_refresh)
        outer.addLayout(btn_col)
        return card

    def _build_kpis(self):
        row = HBox(spacing=14)
        self.k_prefill = KpiCard("预填充速度", "gauge", "accent")
        self.k_prefill.spark = Sparkline(24)
        self.k_prefill.body.insertWidget(2, self.k_prefill.spark)
        row.addWidget(self.k_prefill, 1)
        self.k_decode = KpiCard("解码速度", "zap", "ok")
        row.addWidget(self.k_decode, 1)
        self.k_queue = KpiCard("实时排队", "layers", "info")
        row.addWidget(self.k_queue, 1)
        self.k_experts = KpiCard("显存专家", "memory", "violet")
        self.k_experts.bar = MemBar(5)
        self.k_experts.bar.setFixedHeight(5)
        self.k_experts.body.insertWidget(2, self.k_experts.bar)
        row.addWidget(self.k_experts, 1)
        return row

    def _build_mid(self):
        row = HBox(spacing=14)
        # ---- queue & slots
        q = Card("card", (18, 16, 18, 14), 8)
        qh = HBox(spacing=8)
        qh.addWidget(icon_label("layers", tone="accent", size=16))
        qh.addWidget(label("实时排队与会话槽位", "cardTitle"))
        qh.addStretch(1)
        self.queue_pill = Tag("空闲", "plain")
        qh.addWidget(self.queue_pill)
        q.body.addLayout(qh)
        self.queue_sub = label("", "cardSub")
        q.body.addWidget(self.queue_sub)
        self.queue_box = VBox(spacing=6)
        q.body.addLayout(self.queue_box)
        q.body.addStretch(1)
        row.addWidget(q, 6)

        # ---- experts
        ex = Card("card", (18, 16, 18, 14), 8)
        eh = HBox(spacing=8)
        eh.addWidget(icon_label("cpu", tone="accent", size=16))
        eh.addWidget(label("专家分布", "cardTitle"))
        eh.addStretch(1)
        self.expert_tag = Tag("", "plain")
        eh.addWidget(self.expert_tag)
        ex.body.addLayout(eh)
        self.expert_sub = label("", "cardSub", wrap=True)
        ex.body.addWidget(self.expert_sub)
        self.expert_bar = MemBar(12)
        ex.body.addWidget(self.expert_bar)
        self.expert_legend = QGridLayout()
        self.expert_legend.setHorizontalSpacing(16)
        self.expert_legend.setVerticalSpacing(5)
        ex.body.addLayout(self.expert_legend)
        self.expert_strip = ExpertStrip(50)
        ex.body.addWidget(self.expert_strip)
        self.expert_note = label("", "dim", wrap=True)
        ex.body.addWidget(self.expert_note)
        ex.body.addStretch(1)
        row.addWidget(ex, 5)
        return row

    def _build_requests(self):
        card = Card("card", (18, 16, 18, 14), 8)
        head = HBox(spacing=8)
        head.addWidget(icon_label("clock", tone="accent", size=16))
        head.addWidget(label("请求详情记录", "cardTitle"))
        head.addStretch(1)
        self.req_sub = label("", "dim")
        head.addWidget(self.req_sub)
        card.body.addLayout(head)
        self.req_head = QHBoxLayout()
        self.req_head.setSpacing(6)
        card.body.addLayout(self.req_head)
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background:{rgba(theme.C['border'], theme.C['border_a'])};")
        card.body.addWidget(line)
        self.req_box = VBox(spacing=4)
        card.body.addLayout(self.req_box)
        return card

    # ------------------------------------------------------------------ data
    def _fetch_monitor(self, force=False):
        if self._mon_busy:
            return
        if not force and time.time() - self._mon_at < 4.0:
            return
        self._mon_busy = True

        def done(res):
            self._mon_busy = False
            self._mon_at = time.time()
            if isinstance(res, dict) and res.get("ok"):
                self.monitor = res
            if self.isVisible():
                self._render_requests()

        def fail(_m):
            self._mon_busy = False
            self._mon_at = time.time()

        api.run_async(lambda: api.http_json("GET", "/api/monitor", timeout=6), done, fail)

    def on_show(self):
        self.refresh(force_monitor=True)

    def refresh(self, force_monitor=False):
        st = self.app.status or {}
        svc = st.get("service") or {}
        live = st.get("live") or {}
        op = svc.get("state") in ("ready", "external")
        self.live_pill.set_state("LIVE" if op else "OFFLINE", "ok" if op else "idle")
        self.btn_official.setEnabled(True)
        self._render_kpis(st, live, op)
        self._render_queue(st, live, op)
        self._render_experts(st, live, op)
        if op:
            self._fetch_monitor(force_monitor)
        self._render_requests()

    # ------------------------------------------------------------------ render: KPIs
    def _render_kpis(self, st, live, op):
        best = (live.get("best") or {})
        bp = best.get("prefill") or {}
        bd = best.get("decode") or {}
        pf_live = float(live.get("prefill_tok_s") or 0)
        pf_last = float(live.get("prefill_tok_s_last") or 0)
        generating = op and live.get("state") == "generating"
        # prefill
        k = self.k_prefill
        if op and pf_live > 0:
            k.value.setText(_fmt_s(pf_live))
            k.value_small.setText("tok/s")
            k.set_tag("平均" if generating else "最近", "accent")
        elif op and pf_last > 0:
            k.value.setText(_fmt_s(pf_last))
            k.value_small.setText("tok/s")
            k.set_tag("上次", "accent")
        else:
            k.value.setText("—")
            k.value_small.setText("暂无")
            k.set_tag("", "plain")
        hist_pf = (live.get("history") or {}).get("prefill_tok_s_mean") or []
        k.spark.set_values([float(x or 0) for x in hist_pf[-40:]] if len(hist_pf) >= 2 else [])
        k.sub_left.setText(f"上次 {_fmt_s(pf_last)}" if pf_last > 0 else "等待请求")
        k.sub_right.setText(f"最佳 {_fmt_s(bp.get('tok_s'))}" if bp.get("tok_s") else "")
        tip = []
        if bp.get("tok_s"):
            tip.append(f"最佳 {_fmt_s(bp['tok_s'])} tok/s")
        if bp.get("read_tokens"):
            tip.append(f"读取 {int(bp['read_tokens']):,} tokens")
        k.setToolTip(" · ".join(tip) or "预填充（prompt 处理）速度")
        # decode
        d = self.k_decode
        tok = float(live.get("tok_s") or 0)
        reqs = live.get("requests") or []
        last_d = next((float(r.get("decode_tok_s")) for r in reqs if r and float(r.get("decode_tok_s") or 0) > 0.01), 0.0)
        if generating and tok > 0.05:
            d.value.setText(_fmt_s(tok))
            d.value_small.setText("tok/s")
            d.set_tag("实时", "ok")
        elif last_d > 0:
            d.value.setText(_fmt_s(last_d))
            d.value_small.setText("tok/s")
            d.set_tag("上次", "accent")
        else:
            d.value.setText("—")
            d.value_small.setText("暂无")
            d.set_tag("", "plain")
        totals = live.get("totals") or {}
        written = float(totals.get("written") or 0)
        dms = float(totals.get("decode_ms") or 0)
        avg = written / (dms / 1000.0) if written > 0 and dms > 0 else 0
        d.sub_left.setText(f"平均 {_fmt_s(avg)}" if avg else ("生成中" if generating else "去对话一次"))
        d.sub_right.setText(f"最佳 {_fmt_s(bd.get('tok_s'))}" if bd.get("tok_s") else "")
        # queue
        q = self.k_queue
        queued = int(live.get("queued") or 0)
        slots = live.get("slots") or {}
        qdepth = int(slots.get("queue_depth") or queued or 0)
        active = int(slots.get("active") or 0)
        total_slots = int(slots.get("total") or 0)
        q.value.setText(str(queued))
        q.value_small.setText("个等待")
        if queued > 0:
            q.set_tag("排队中", "warn")
        elif generating:
            q.set_tag("运行中", "ok")
        elif op:
            q.set_tag("空闲", "plain")
        else:
            q.set_tag("", "plain")
        q.sub_left.setText(f"运行中 {active} / {total_slots} 槽位" if total_slots else "尚未加载槽位")
        pre = int(live.get("preempted") or 0)
        q.sub_right.setText(f"队列深度 {qdepth}" + (f" · 抢占 {pre}" if pre else ""))
        # experts
        e = self.k_experts
        eng = live.get("engine") or {}
        total_ex = int(eng.get("expert_total") or 0)
        in_vram = int(eng.get("expert_slots") or 0)
        if total_ex > 0:
            pct = max(0.0, min(100.0, in_vram / total_ex * 100))
            e.value.setText(f"{in_vram:,}")
            e.value_small.setText(f"/ {total_ex:,}")
            e.set_tag(f"{round(pct)}% 在显存", "ok" if pct >= 80 else "info")
            e.bar.set_segments([(pct / 100.0, qc("violet")), (1 - pct / 100.0, qc("panel3"))])
            e.sub_left.setText(f"专家缓存 {api.fmt_gb_mib(eng.get('expert_cache_mib'))}")
            e.sub_right.setText(f"剩余 {int(eng.get('expert_slots') or 0) - in_vram:,} 个在内存" if in_vram else "")
        else:
            e.value.setText("—")
            e.value_small.setText("")
            e.set_tag("", "plain")
            e.sub_left.setText("服务就绪后显示")
            e.sub_right.setText("")

    # ------------------------------------------------------------------ render: queue & slots
    def _clear(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _render_queue(self, st, live, op):
        self._clear(self.queue_box)
        queued = int(live.get("queued") or 0)
        slots = live.get("slots") or {}
        queue = live.get("queue") or []
        slot_table = live.get("slot_table") or []
        self.queue_pill.setText(f"等待 {queued}" if queued else ("运行中" if op and live.get("state") == "generating" else "空闲"))
        self.queue_pill.set_tone("warn" if queued else ("ok" if op and live.get("state") == "generating" else "plain"))
        self.queue_sub.setText(
            f"并发槽位 {slots.get('active', 0)} / {slots.get('total', 0)} · 队列深度 {slots.get('queue_depth', queued)} · 排队请求 {queued} 个"
            + (f" · 被抢占 {live.get('preempted')} 次" if live.get("preempted") else "")
        )
        if not op:
            self.queue_box.addWidget(label("服务未启动。启动后这里会实时显示排队请求、槽位占用和每个槽位的生成速度。", "muted", wrap=True))
            return
        # queue items
        if queue:
            for i, q in enumerate(queue[:6]):
                row = QFrame()
                row.setObjectName("innerBox")
                h = HBox(row, (11, 7, 11, 7), 8)
                h.addWidget(icon_label("clock", tone="accent", size=14))
                api_name = str(q.get("api") or q.get("path") or "请求")
                model = str(q.get("model") or "—")
                h.addWidget(label(f"#{i + 1} {api_name} · {model}", "factVal"))
                h.addStretch(1)
                h.addWidget(label(f"{int(q.get('prompt_tokens') or 0):,} tokens", "dim"))
                waited = q.get("waited_s")
                if waited is not None:
                    h.addWidget(Tag(f"已等 {float(waited):.1f}s", "warn"))
                self.queue_box.addWidget(row)
        else:
            note = "当前没有等待中的请求。" if op else ""
            if note:
                self.queue_box.addWidget(label(note, "dim"))
        # slot table
        rows = slot_table or []
        if not rows and (live.get("live_models") or []):
            rows = []
        if rows:
            self.queue_box.addWidget(label("会话槽位", "dim"))
            for s in rows[:6]:
                row = QFrame()
                row.setObjectName("innerBox")
                h = HBox(row, (11, 8, 11, 8), 8)
                sid = s.get("id", "?")
                is_proc = bool(s.get("is_processing"))
                state = str(s.get("state") or ("生成中" if is_proc else "空闲"))
                h.addWidget(Tag(f"槽位 {sid}", "accent" if is_proc else "plain"))
                col = VBox(spacing=0)
                title = f"{s.get('api') or s.get('model') or '模型'}"
                col.addWidget(label(title, "factVal"))
                bits = []
                if s.get("model"):
                    bits.append(str(s.get("model")))
                if s.get("n_ctx"):
                    bits.append(f"上下文 {api.fmt_ctx(s.get('n_ctx'))}")
                if s.get("ctx_used"):
                    bits.append(f"已用 {int(s.get('ctx_used') or 0):,}")
                if s.get("prompt_tokens"):
                    bits.append(f"输入 {int(s.get('prompt_tokens') or 0):,}")
                if s.get("generated"):
                    bits.append(f"输出 {int(s.get('generated') or 0):,}")
                col.addWidget(label(" · ".join(bits) or state, "dim"))
                h.addLayout(col, 1)
                if s.get("tok_s"):
                    h.addWidget(label(f"{_fmt_s(s.get('tok_s'))} tok/s", "factVal"))
                if s.get("ttft_s"):
                    h.addWidget(label(f"首字 {float(s.get('ttft_s')):.2f}s", "dim"))
                h.addWidget(Tag(state, "ok" if is_proc else "plain"))
                self.queue_box.addWidget(row)
        elif not queue:
            self.queue_box.addWidget(label("当前没有活动会话，槽位全部空闲。", "dim"))

    # ------------------------------------------------------------------ render: experts
    def _render_experts(self, st, live, op):
        eng = live.get("engine") or {}
        em = live.get("experts_map") or {}
        total_ex = int(eng.get("expert_total") or em.get("total") or 0)
        in_vram = int(eng.get("expert_slots") or 0)
        tier = em.get("tier") or []
        routed = em.get("routed") or []
        recent = em.get("recent") or []
        self.expert_tag.setText(f"{em.get('kind') or 'experts'} · {em.get('window_s', 1)}s 窗口" if em else "")
        if not op or not total_ex:
            self.expert_sub.setText("服务就绪后显示显存/内存专家分布与最近路由热力图。" if not op else "官方 metrics 暂未返回 experts_map。")
            self.expert_bar.set_segments([(1.0, qc("panel3"))])
            self._clear(self.expert_legend)
            self.expert_strip.set_data([], [])
            self.expert_note.setText("")
            return
        pct = max(0.0, min(100.0, in_vram / total_ex * 100))
        ram_ex = max(0, total_ex - in_vram)
        self.expert_sub.setText(
            f"模型共 {total_ex:,} 个专家：{in_vram:,} 个常驻显存（{round(pct)}%），{ram_ex:,} 个放内存按需调度。"
        )
        self.expert_bar.set_segments([(pct / 100.0, qc("violet")), (1 - pct / 100.0, qc("info"))])
        self._clear(self.expert_legend)
        items = [
            ("#a78bfa", "显存专家", f"{in_vram:,} 个"),
            ("#38bdf8", "内存专家", f"{ram_ex:,} 个"),
            ("#ff8a3d", "专家缓存", api.fmt_gb_mib(eng.get("expert_cache_mib"))),
            ("#6f7a89", "总专家数", f"{total_ex:,} 个"),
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
            self.expert_legend.addWidget(holder, i // 2, i % 2)
        self.expert_strip.set_data(tier, recent)
        active = sum(1 for x in tier if x)
        routed_n = sum(int(x or 0) for x in routed)
        self.expert_note.setText(
            f"热力图每格 = 专家组（共 {len(tier) or 576} 组）：橙色越深说明该组驻留显存，绿色表示最近被路由。当前窗口内活跃 {active} 组 · 路由 {routed_n} 次。"
        )

    # ------------------------------------------------------------------ render: requests
    def _merged_requests(self, live):
        mreqs = self.monitor.get("requests") if isinstance(self.monitor, dict) else []
        mreqs = mreqs if isinstance(mreqs, list) else []
        lreqs = live.get("requests") if isinstance(live.get("requests"), list) else []
        out = []
        if mreqs:
            for r in mreqs[:40]:
                usage = r.get("usage") or {}
                tim = r.get("timings") or {}
                pt = int(usage.get("prompt_tokens") or 0)
                ct = int(usage.get("completion_tokens") or 0)
                cached = int(((usage.get("prompt_tokens_details") or {}).get("cached_tokens")) or 0)
                st_at = float(r.get("started_at") or 0)
                # find matching metrics request (for slot / pcie / ssd / prefill ms)
                match = None
                for lr in lreqs:
                    if lr and abs(float(lr.get("time") or 0) - st_at) < 3.0:
                        match = lr
                        break
                if match is None and lreqs:
                    # fall back to nearest by time
                    cands = [lr for lr in lreqs if lr and lr.get("time")]
                    if cands:
                        match = min(cands, key=lambda lr: abs(float(lr.get("time") or 0) - st_at))
                        if abs(float(match.get("time") or 0) - st_at) > 15:
                            match = None
                pm = float(tim.get("prompt_ms") or (match or {}).get("prompt_ms") or 0)
                pf_s = float(tim.get("prompt_per_second") or 0)
                if pf_s <= 0 and pm > 0 and pt > 0:
                    fresh = max(0, pt - cached) if cached > 0 else pt
                    if fresh > 0:
                        pf_s = fresh / (pm / 1000.0)
                dec = tim.get("predicted_per_second")
                if dec is None and match:
                    dec = match.get("decode_tok_s")
                out.append({
                    "id": r.get("id") or (match or {}).get("id") or "",
                    "path": r.get("path") or (match or {}).get("path") or "",
                    "model": r.get("model") or "",
                    "slot": (match or {}).get("slot"),
                    "time": st_at or float((match or {}).get("time") or 0),
                    "duration_s": r.get("wallclock_s") if r.get("wallclock_s") is not None else (match or {}).get("duration_s"),
                    "finish": r.get("state") or (match or {}).get("finish") or "",
                    "prompt_tokens": pt or int((match or {}).get("prompt_tokens") or 0),
                    "reused": cached or int((match or {}).get("reused") or 0),
                    "output_tokens": ct or int((match or {}).get("output_tokens") or 0),
                    "prompt_ms": pm,
                    "prefill_tok_s": pf_s,
                    "ttft_s": r.get("first_token_s") if r.get("first_token_s") is not None else (match or {}).get("ttft_s"),
                    "decode_tok_s": dec,
                    "drafts_offered": int(tim.get("draft_n") or (match or {}).get("drafts_offered") or 0),
                    "drafts_accepted": int(tim.get("draft_n_accepted") or (match or {}).get("drafts_accepted") or 0),
                    "pcie_share": (match or {}).get("pcie_share"),
                    "ssd_share": (match or {}).get("ssd_share"),
                    "http_status": r.get("http_status"),
                    "error": r.get("error"),
                    "raw": r,
                    "metric": match,
                })
        else:
            for r in lreqs[:40]:
                if not r:
                    continue
                pt = int(r.get("prompt_tokens") or 0)
                reused = int(r.get("reused") or 0)
                pm = float(r.get("prompt_ms") or 0)
                fresh = max(0, pt - reused) if reused > 0 else pt
                out.append({
                    "id": r.get("id") or "", "path": r.get("path") or "", "model": "",
                    "slot": r.get("slot"), "time": float(r.get("time") or 0),
                    "duration_s": r.get("duration_s"), "finish": r.get("finish") or "",
                    "prompt_tokens": pt, "reused": reused, "output_tokens": int(r.get("output_tokens") or 0),
                    "prompt_ms": pm,
                    "prefill_tok_s": (fresh / (pm / 1000.0)) if fresh > 0 and pm > 0 else 0.0,
                    "ttft_s": r.get("ttft_s"), "decode_tok_s": r.get("decode_tok_s"),
                    "drafts_offered": int(r.get("drafts_offered") or 0),
                    "drafts_accepted": int(r.get("drafts_accepted") or 0),
                    "pcie_share": r.get("pcie_share"), "ssd_share": r.get("ssd_share"),
                    "http_status": None, "error": None, "raw": None, "metric": r,
                })
        out.sort(key=lambda x: x.get("time") or 0, reverse=True)
        return out

    def _render_requests(self):
        self._clear(self.req_head)
        self._clear(self.req_box)
        st = self.app.status or {}
        live = st.get("live") or {}
        op = ((st.get("service") or {}).get("state") in ("ready", "external"))
        reqs = self._merged_requests(live) if op else []
        inflight = self.monitor.get("in_flight") if isinstance(self.monitor, dict) else 0
        self.req_sub.setText(
            f"共 {len(reqs)} 条 · 进行中 {inflight or 0} · 容量 {self.monitor.get('capacity') or '—'}"
            + (f" · 更新于 {time.strftime('%H:%M:%S', time.localtime(self._mon_at))}" if self._mon_at else "")
        )
        cols = [("时间", 64), ("接口", 132), ("状态", 48), ("输入", 70), ("缓存", 62), ("预填充", 70),
                ("首字", 52), ("输出", 56), ("解码 tok/s", 74), ("草稿", 62), ("耗时", 54)]
        for name, width in cols:
            l = label(name, "dim")
            l.setFixedWidth(width)
            self.req_head.addWidget(l)
        self.req_head.addStretch(1)
        self.req_head.addWidget(label("详情", "dim"))
        if not op:
            self.req_box.addWidget(label("服务未启动。启动并发出请求后，这里会列出每一条请求的输入/输出 tokens、缓存命中、预填充与解码速度、首字延迟和草稿接受情况。", "muted", wrap=True))
            return
        if not reqs:
            self.req_box.addWidget(label("还没有请求记录。去「对话测试」聊一句，或者接入客户端发一个请求，这里就会实时出现。", "muted", wrap=True))
            return
        for r in reqs[:18]:
            row = QFrame()
            row.setObjectName("innerBox")
            h = HBox(row, (9, 6, 9, 6), 6)
            ts = label(api.fmt_clock(r.get("time")), "mono")
            ts.setFixedWidth(64)
            h.addWidget(ts)
            path_l = ElidedLabel(str(r.get("path") or "—"))
            path_l.setFixedWidth(132)
            path_l.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
            path_l.setToolTip(str(r.get("path") or ""))
            h.addWidget(path_l)
            fin = str(r.get("finish") or "").lower()
            flabel, ftone = FINISH_LABEL.get(fin, (fin or "—", "plain"))
            if r.get("error"):
                flabel, ftone = "错误", "danger"
            holder = QWidget()
            holder.setFixedWidth(48)
            hv = HBox(holder, (0, 0, 0, 0), 0)
            hv.addWidget(Tag(flabel, ftone))
            hv.addStretch(1)
            h.addWidget(holder)
            pt = int(r.get("prompt_tokens") or 0)
            reused = int(r.get("reused") or 0)
            hit = (reused / pt * 100.0) if pt > 0 else 0.0
            cells = [
                (f"{pt:,}" if pt else "—", 70),
                (f"{round(hit)}%" if pt > 0 else "—", 62),
                (_fmt_s(r.get("prefill_tok_s")), 70),
                (_fmt_sec(r.get("ttft_s")), 52),
                (f"{int(r.get('output_tokens') or 0):,}" if r.get("output_tokens") else "—", 56),
                (_fmt_s(r.get("decode_tok_s")), 74),
                (f"{r.get('drafts_accepted', 0)}/{r.get('drafts_offered', 0)}" if r.get("drafts_offered") else "—", 62),
                (_fmt_sec(r.get("duration_s"), 1), 54),
            ]
            for txt, width in cells:
                l = label(txt, "factVal" if txt != "—" else "dim")
                l.setFixedWidth(width)
                h.addWidget(l)
            h.addStretch(1)
            btn = QPushButton("查看")
            btn.setObjectName("pillBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("padding:3px 8px; font-size:11px;")
            btn.clicked.connect(lambda _=False, rr=r: self._show_detail(rr))
            h.addWidget(btn)
            self.req_box.addWidget(row)

    def _show_detail(self, r):
        raw = r.get("raw") or {}
        metric = r.get("metric") or {}
        lines = []
        def add(k, v):
            if v not in (None, "", [], {}):
                lines.append(f"{k}：{v}")
        add("请求 ID", r.get("id"))
        add("接口路径", r.get("path"))
        add("模型", r.get("model") or metric.get("model"))
        add("槽位", r.get("slot"))
        add("状态", r.get("finish") or raw.get("state"))
        add("HTTP 状态", r.get("http_status"))
        add("开始时间", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(r.get("time") or 0)) if r.get("time") else "")
        add("总耗时", _fmt_sec(r.get("duration_s"), 3))
        add("首字延迟 TTFT", _fmt_sec(r.get("ttft_s"), 3))
        add("输入 tokens", r.get("prompt_tokens"))
        add("缓存命中 tokens", f"{r.get('reused', 0)}（{round((r.get('reused') or 0) / max(1, r.get('prompt_tokens') or 1) * 100)}%）")
        add("输出 tokens", r.get("output_tokens"))
        add("预填充耗时", f"{r.get('prompt_ms') or 0:.1f} ms")
        add("预填充速度", f"{_fmt_s(r.get('prefill_tok_s'))} tok/s")
        add("解码速度", f"{_fmt_s(r.get('decode_tok_s'))} tok/s")
        add("草稿接受", f"{r.get('drafts_accepted', 0)} / {r.get('drafts_offered', 0)}")
        add("专家来源（PCIe 占比）", metric.get("pcie_share"))
        add("专家来源（SSD 占比）", metric.get("ssd_share"))
        add("错误", r.get("error"))
        body = "\n".join(lines)
        extra = ""
        if raw:
            extra += "\n\n—— 官方 /api/monitor 原始记录 ——\n" + json.dumps(raw, ensure_ascii=False, indent=2)
        if metric:
            extra += "\n\n—— 官方 /metrics requests 原始记录 ——\n" + json.dumps(metric, ensure_ascii=False, indent=2)
        dlg = QDialog(self)
        dlg.setWindowTitle("请求详情")
        dlg.resize(720, 560)
        v = QVBoxLayout(dlg)
        v.setContentsMargins(14, 14, 14, 12)
        v.setSpacing(10)
        view = QTextBrowser()
        view.setObjectName("logView")
        view.setStyleSheet(
            f"QTextBrowser {{ background:{theme.C['terminal_bg']}; color:#d6dde8; border:1px solid {rgba(theme.C['border'], theme.C['border_a'])};"
            " border-radius:10px; padding:10px; font-family:'Cascadia Code','Consolas',monospace; font-size:11.5px; }"
        )
        view.setPlainText(body + extra)
        v.addWidget(view, 1)
        row = QHBoxLayout()
        row.addStretch(1)
        copy_btn = QPushButton("复制详情")
        copy_btn.setObjectName("outline")
        copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        copy_btn.clicked.connect(lambda: self.app.copy_text(body + extra, "请求详情"))
        close_btn = QPushButton("关闭")
        close_btn.setObjectName("primary")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(dlg.accept)
        row.addWidget(copy_btn)
        row.addWidget(close_btn)
        v.addLayout(row)
        dlg.exec()
