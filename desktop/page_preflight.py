"""内存预检 page: run doctor + config check + gpu-plan, show verdict, memory anatomy, KV table and advice."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget

import api
import icons
import theme
from theme import qc, rgba
from ui_kit import Card, HBox, MemBar, Tag, VBox, icon_label, label


class PreflightPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.busy = False
        self._build()
        self.refresh()

    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 14)
        # ---- header card
        head = Card("card", (18, 16, 18, 16), 10)
        hrow = HBox(spacing=12)
        col = VBox(spacing=2)
        trow = HBox(spacing=8)
        trow.addWidget(icon_label("gauge", tone="accent", size=17))
        trow.addWidget(label("内存预检", "cardTitle"))
        trow.addStretch(1)
        col.addLayout(trow)
        col.addWidget(label("启动前先算账：同时调用 doctor、config check 和 --gpu-plan，算出显存够不够、多少专家会借用内存、每种 KV 能开多大上下文。", "cardSub", wrap=True))
        hrow.addLayout(col, 1)
        self.run_btn = QPushButton("  运行内存预检")
        self.run_btn.setObjectName("primary")
        self.run_btn.setIcon(icons.icon("play", "#ffffff", 15))
        self.run_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.run_btn.setFixedHeight(40)
        self.run_btn.clicked.connect(self._run)
        hrow.addWidget(self.run_btn, 0, Qt.AlignmentFlag.AlignVCenter)
        head.body.addLayout(hrow)
        self.running_note = label("", "dim")
        head.body.addWidget(self.running_note)
        root.addWidget(head)

        # ---- verdict
        self.verdict_card = Card("card", (18, 16, 18, 16), 8)
        vh = HBox(spacing=10)
        self.v_icon = icon_label("circle-check", tone="ok", size=22)
        vh.addWidget(self.v_icon, 0, Qt.AlignmentFlag.AlignTop)
        vcol = VBox(spacing=3)
        vrow = HBox(spacing=8)
        self.v_title = label("", "cardTitle")
        self.v_title.setStyleSheet("font-size:18px;")
        self.v_tag = Tag("", "ok")
        vrow.addWidget(self.v_title)
        vrow.addWidget(self.v_tag)
        vrow.addStretch(1)
        vcol.addLayout(vrow)
        self.v_meta = label("", "dim", wrap=True)
        vcol.addWidget(self.v_meta)
        vh.addLayout(vcol, 1)
        self.verdict_card.body.addLayout(vh)
        self.issues_box = VBox(spacing=6)
        self.verdict_card.body.addLayout(self.issues_box)
        self.advice_box = VBox(spacing=5)
        self.verdict_card.body.addLayout(self.advice_box)
        root.addWidget(self.verdict_card)

        # ---- memory breakdown + kv table
        row = HBox(spacing=14)
        mem = Card("card", (18, 16, 18, 16), 10)
        mh = HBox(spacing=8)
        mh.addWidget(icon_label("layers", tone="accent", size=16))
        mh.addWidget(label("显存与内存解剖", "cardTitle"))
        mh.addStretch(1)
        mem.body.addLayout(mh)
        self.mem_empty = label("还没有预检结果。点上方「运行内存预检」。", "muted", wrap=True)
        mem.body.addWidget(self.mem_empty)
        self.mem_body = QWidget()
        mb = VBox(self.mem_body, (0, 0, 0, 0), 8)
        self.vram_head = label("", "muted")
        mb.addWidget(self.vram_head)
        self.vram_bar = MemBar(14)
        mb.addWidget(self.vram_bar)
        self.vram_legend = QGridLayout()
        self.vram_legend.setHorizontalSpacing(16)
        self.vram_legend.setVerticalSpacing(6)
        mb.addLayout(self.vram_legend)
        self.ram_head = label("", "muted")
        mb.addWidget(self.ram_head)
        self.ram_bar = MemBar(14)
        mb.addWidget(self.ram_bar)
        self.ram_legend = QGridLayout()
        self.ram_legend.setHorizontalSpacing(16)
        self.ram_legend.setVerticalSpacing(6)
        mb.addLayout(self.ram_legend)
        self.why_note = label("", "muted", wrap=True)
        mb.addWidget(self.why_note)
        mem.body.addWidget(self.mem_body)
        mem.body.addStretch(1)
        row.addWidget(mem, 7)

        side = Card("card", (18, 16, 18, 16), 10)
        sh = HBox(spacing=8)
        sh.addWidget(icon_label("activity", tone="accent", size=16))
        sh.addWidget(label("各 KV 精度的最大上下文", "cardTitle"))
        sh.addStretch(1)
        side.body.addLayout(sh)
        self.kv_empty = label("预检后这里会列出每种 KV 精度能启动 / 能放下的上下文长度。", "muted", wrap=True)
        side.body.addWidget(self.kv_empty)
        self.kv_grid = QGridLayout()
        self.kv_grid.setHorizontalSpacing(12)
        self.kv_grid.setVerticalSpacing(7)
        side.body.addLayout(self.kv_grid)
        side.body.addSpacing(6)
        self.doctor_title = label("环境检查（doctor）", "muted")
        side.body.addWidget(self.doctor_title)
        self.doctor_box = VBox(spacing=5)
        side.body.addLayout(self.doctor_box)
        side.body.addStretch(1)
        row.addWidget(side, 5)
        root.addLayout(row)
        root.addStretch(1)

    # ------------------------------------------------------------------ actions
    def _run(self):
        if self.busy:
            return
        self.busy = True
        self.run_btn.setEnabled(False)
        self.run_btn.setText("  正在预检…")
        self.running_note.setText("正在同时运行 doctor、config check 和 gpu-plan，通常需要 5–15 秒…")
        draft = self.app.draft or {}
        body = {"draft": draft, "model_index": self.app.active_idx}
        api.run_async(lambda: api.http_json("POST", "/api/preflight", body, timeout=240), self._done, self._fail)

    def _done(self, res):
        self.busy = False
        self.run_btn.setEnabled(True)
        self.run_btn.setText("  运行内存预检")
        self.running_note.setText("")
        if not res.get("ok"):
            self.app.toast(res.get("message") or "预检失败", "error")
            return
        pf = res.get("preflight") or {}
        self.app.preflight = pf
        if pf.get("ok"):
            lvl = pf.get("level")
            if lvl == "fits":
                self.app.toast("预检通过：全部专家都能装进显存", "ok")
            else:
                host = (((pf.get("plan") or {}).get("memory") or {}).get("host") or {})
                self.app.toast(f"预检通过：{int(host.get('experts') or 0):,} 个专家会借用内存，可以启动", "ok")
        else:
            issues = pf.get("issues") or []
            self.app.toast((issues[0].get("message") if issues and isinstance(issues[0], dict) else "") or "当前配置无法启动", "error")
        self.refresh()
        self.app.on_preflight_changed()

    def _fail(self, msg):
        self.busy = False
        self.run_btn.setEnabled(True)
        self.run_btn.setText("  运行内存预检")
        self.running_note.setText("")
        self.app.toast(f"预检失败：{msg}", "error")

    # ------------------------------------------------------------------ render
    def refresh(self):
        st = self.app.status or {}
        state = ((st.get("service") or {}).get("state")) or "stopped"
        if self.busy:
            pass
        elif state in ("ready", "external"):
            self.running_note.setText("服务正在运行：预检会按「替换当前服务」来估算可回收的显存和主机内存。")
        else:
            self.running_note.setText("服务未运行：预检按全新启动来估算。")
        pf = self.app.preflight
        if not pf:
            self.verdict_card.hide()
            self.mem_body.hide()
            self.mem_empty.show()
            self.kv_empty.show()
            self.doctor_title.hide()
            self._clear(self.doctor_box)
            self._clear_grid(self.kv_grid)
            return
        self.verdict_card.show()
        ok = bool(pf.get("ok"))
        level = pf.get("level") or pf.get("verdict") or ""
        tone = api.verdict_tone(level) if ok else "danger"
        col = {"ok": theme.C["ok"], "danger": theme.C["danger"], "warn": theme.C["warn"]}[tone]
        self.v_icon.setPixmap(icons.render_pixmap("circle-check" if ok else "alert-triangle", col, size=22))
        self.v_title.setText(api.verdict_label(level) if ok else "当前配置放不下")
        self.v_tag.setText({"fits": "全部进显存", "ram": "专家借用内存", "no": "需要调整"}.get(level, "预检结果") if ok else "未通过")
        self.v_tag.set_tone(tone)
        meta = []
        if pf.get("time_text"):
            meta.append(f"预检时间 {pf['time_text']}")
        p = pf.get("params") or {}
        if p.get("alias"):
            meta.append(f"模型 {p.get('alias')}")
        if p.get("kv"):
            meta.append(f"KV {str(p.get('kv')).upper()}")
        if p.get("max_context"):
            meta.append(f"上下文 {api.fmt_ctx(p.get('max_context'))}")
        if pf.get("adjusted"):
            meta.append(f"已按运行中替换修正（回收 {int(pf.get('reclaim_mib') or 0):,} MiB 显存 / {int(pf.get('ram_reclaim_mib') or 0):,} MiB 内存）")
        self.v_meta.setText(" · ".join(meta))
        # issues
        self._clear(self.issues_box)
        for it in pf.get("issues") or []:
            msg = it.get("message") if isinstance(it, dict) else str(it)
            if not msg:
                continue
            box = QFrame()
            box.setObjectName("noticeDanger")
            h = HBox(box, (11, 8, 11, 8), 8)
            h.addWidget(icon_label("alert-triangle", tone="danger", size=15))
            lb = label(str(msg), "muted", wrap=True)
            h.addWidget(lb, 1)
            self.issues_box.addWidget(box)
        # advice
        self._clear(self.advice_box)
        for a in pf.get("advice") or []:
            row = HBox(spacing=7)
            row.addWidget(icon_label("lightbulb", tone="accent", size=14))
            lb = label(str(a), "muted", wrap=True)
            row.addWidget(lb, 1)
            holder = QWidget()
            holder.setLayout(row)
            self.advice_box.addWidget(holder)

        # ---- memory breakdown
        mem = (pf.get("plan") or {}).get("memory")
        card0 = ((mem or {}).get("cards") or [None])[0] if mem else None
        if mem and card0:
            self.mem_empty.hide()
            self.mem_body.show()
            total = float(card0.get("total") or 0)
            used = float(card0.get("used") or 0)
            weights = float(card0.get("weights") or 0)
            kvb = float((card0.get("kv") or {}).get("bytes") or 0)
            runtime = float(card0.get("runtime") or 0) + float(card0.get("workspace") or 0)
            experts = float((card0.get("experts") or {}).get("bytes") or 0)
            free = max(0.0, total - used)
            denom = max(1.0, total)
            self.vram_head.setText(f"显卡显存 · 占用 {api.fmt_gb_bytes(used)} / 共 {api.fmt_gb_bytes(total)}（{int(card0.get('device') or 0)} 号卡）")
            self.vram_bar.set_segments([(weights / denom, qc("#5b8def")), (kvb / denom, qc("#a78bfa")), (runtime / denom, qc("#48b7c9")), (experts / denom, qc("#ff8a3d")), (free / denom, qc("text3", 0.16))])
            self._fill_legend(self.vram_legend, [
                ("#5b8def", "权重", api.fmt_gb_bytes(weights)),
                ("#a78bfa", "KV 缓存", api.fmt_gb_bytes(kvb)),
                ("#48b7c9", "运行缓冲", api.fmt_gb_bytes(runtime)),
                ("#ff8a3d", "显存专家", api.fmt_gb_bytes(experts)),
                ("#6f7a89", "空闲显存", api.fmt_gb_bytes(free)),
                ("#38bdf8", "GPU 总显存", api.fmt_gb_bytes(total)),
            ], 3)
            host = mem.get("host") or {}
            htotal = float(host.get("total") or 0)
            hexp = float(host.get("expert_bytes") or 0)
            hple = float(host.get("ple") or 0)
            hpinned = float(host.get("pinned") or 0)
            hother = max(0.0, htotal - hexp - hple - hpinned)
            hd = max(1.0, htotal)
            self.ram_head.setText(f"系统内存 · 需要 {api.fmt_gb_bytes(htotal)} / 启动前可用 {api.fmt_gb_bytes(host.get('available') or 0)}")
            self.ram_bar.set_segments([(hexp / hd, qc("#ffb224")), (hple / hd, qc("#f472b6")), (hpinned / hd, qc("#38bdf8")), (hother / hd, qc("text3", 0.16))])
            self._fill_legend(self.ram_legend, [
                ("#ffb224", f"内存专家（{int(host.get('experts') or 0):,} 个）", api.fmt_gb_bytes(hexp)),
                ("#f472b6", f"PLE 表（{host.get('ple_mode') or '—'}）", api.fmt_gb_bytes(hple)),
                ("#38bdf8", "固定驻留", api.fmt_gb_bytes(hpinned)),
                ("#6f7a89", "其他/余量", api.fmt_gb_bytes(hother)),
            ], 2)
            why = api.friendly_why(mem.get("why"), mem)
            self.why_note.setText(("说明：" + why) if why else "")
            self.why_note.setVisible(bool(why))
        else:
            self.mem_body.hide()
            self.mem_empty.show()
            self.mem_empty.setText("这次预检没有拿到 gpu-plan 的显存解剖结果" + (f"（{pf.get('plan_error')}）" if pf.get("plan_error") else "。"))

        # ---- kv table
        lc = (mem or {}).get("largest_context") if mem else None
        self._clear_grid(self.kv_grid)
        if isinstance(lc, dict) and lc:
            all_zero = all(
                isinstance(v, dict) and not int(v.get("starts") or 0) and not int(v.get("fits") or 0)
                for v in lc.values()
            )
            replaced = bool(pf.get("adjusted")) and all_zero
            if replaced:
                self.kv_empty.show()
                self.kv_empty.setText("这次预检是按「替换运行中的服务」估算的，Basalt 没有给出各 KV 精度的最大上下文；先停止服务再预检，可以看到完整的对照表。")
            else:
                self.kv_empty.hide()
            heads = ["KV 精度", "能启动的上下文", "满载能放下的上下文"]
            for j, htxt in enumerate(heads):
                self.kv_grid.addWidget(label(htxt, "dim"), 0, j)
            r = 1
            cur_kv = str((mem or {}).get("kv") or "")
            for k, v in lc.items():
                if not isinstance(v, dict):
                    continue
                starts = int(v.get("starts") or 0)
                fits = int(v.get("fits") or 0)
                name = label(str(k).upper() + ("  ← 当前" if str(k) == cur_kv else ""), "factVal" if str(k) == cur_kv else "muted")
                self.kv_grid.addWidget(name, r, 0)
                if replaced:
                    self.kv_grid.addWidget(label("—", "dim"), r, 1)
                    self.kv_grid.addWidget(label("—", "dim"), r, 2)
                else:
                    self.kv_grid.addWidget(label(f"{starts:,}（{api.fmt_ctx(starts)}）" if starts else "放不下", "muted"), r, 1)
                    self.kv_grid.addWidget(label(f"{fits:,}（{api.fmt_ctx(fits)}）" if fits else "全部借用内存", "muted"), r, 2)
                r += 1
        else:
            self.kv_empty.show()
            self.kv_empty.setText("这次预检没有返回各 KV 精度的上下文数据。")

        # ---- doctor
        self._clear(self.doctor_box)
        checks = ((pf.get("doctor") or {}).get("checks")) or []
        if checks:
            self.doctor_title.show()
            for ck in checks[:10]:
                stt = str(ck.get("status") or "").lower()
                col = {"ok": theme.C["ok"], "warn": theme.C["warn"], "fail": theme.C["danger"], "error": theme.C["danger"]}.get(stt, theme.C["text3"])
                row = HBox(spacing=7)
                dot = QLabel()
                dot.setFixedSize(8, 8)
                dot.setStyleSheet(f"background:{col}; border-radius:4px;")
                row.addWidget(dot)
                lb = label(f"{ck.get('id') or ''}：{ck.get('message') or ''}", "muted", wrap=True)
                row.addWidget(lb, 1)
                holder = QWidget()
                holder.setLayout(row)
                self.doctor_box.addWidget(holder)
            cc = pf.get("config_check") or {}
            if cc and cc.get("ok") is False:
                box = QFrame()
                box.setObjectName("noticeDanger")
                h = HBox(box, (10, 7, 10, 7), 7)
                h.addWidget(icon_label("alert-triangle", tone="danger", size=14))
                errs = cc.get("errors") or []
                h.addWidget(label("配置检查未通过：" + ("；".join(str(e) for e in errs[:3]) or "未知错误"), "muted", wrap=True), 1)
                self.doctor_box.addWidget(box)
        else:
            self.doctor_title.hide()

    def _clear(self, box):
        while box.count():
            item = box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _clear_grid(self, grid):
        while grid.count():
            item = grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _fill_legend(self, grid, items, cols):
        self._clear_grid(grid)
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
            grid.addWidget(holder, i // cols, i % cols)
