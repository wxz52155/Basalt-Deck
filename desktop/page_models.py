"""模型与预设 page: pick model, presets, context/KV/concurrency settings, save draft, recommendations."""
import copy

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
                               QSizePolicy, QSlider, QSpinBox, QVBoxLayout, QWidget)

import api
import icons
import theme
from theme import qc, rgba
from ui_kit import Card, HBox, Tag, VBox, icon_label, label

FALLBACK_KV = ["nvfp4", "int8", "fp16", "k8v4", "k8v5"]
KV_LABELS = {"fp16": "FP16（最占显存）", "int8": "INT8（均衡）", "nvfp4": "NVFP4（最省显存）", "k8v4": "K8V4（实验）", "k8v5": "K8V5（实验）"}
VISION_LABELS = {"off": "关闭（纯文本）", "dynamic": "按需（dynamic）", "cpu": "CPU（慢，不占显存）"}
POOL_LABELS = {"on": "弹性增长（推荐）", "full": "整段预占", "off": "关闭"}
PLE_LABELS = {"direct": "按需读 SSD（direct）", "ram": "锁进内存（ram）"}


class ModelsPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self._loading = False
        self._build()
        self.rebuild()

    # ------------------------------------------------------------------ build
    def _build(self):
        root = VBox(self, (0, 0, 0, 8), 14)
        top = HBox(spacing=14)
        # ---- configured models
        left = Card("card", (18, 16, 18, 16), 10)
        head = HBox(spacing=8)
        head.addWidget(icon_label("cube", tone="accent", size=16))
        head.addWidget(label("模型列表", "cardTitle"))
        head.addStretch(1)
        refresh = QPushButton("重新扫描")
        refresh.setObjectName("ghost")
        refresh.setIcon(icons.icon("refresh", theme.C["text2"], 13))
        refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh.clicked.connect(self.app.refresh_catalog)
        head.addWidget(refresh)
        left.body.addLayout(head)
        left.body.addWidget(label("选中一个模型作为「当前模型」：点「启动服务」时会直接部署它，右侧可调整它的参数。", "cardSub", wrap=True))
        self.model_box = VBox(spacing=8)
        left.body.addLayout(self.model_box)
        left.body.addStretch(1)
        top.addWidget(left, 6)

        # ---- settings
        right = Card("card", (18, 16, 18, 16), 10)
        rhead = HBox(spacing=8)
        rhead.addWidget(icon_label("sliders", tone="accent", size=16))
        rhead.addWidget(label("运行参数", "cardTitle"))
        rhead.addStretch(1)
        self.active_tag = Tag("", "accent")
        rhead.addWidget(self.active_tag)
        right.body.addLayout(rhead)

        # presets
        right.body.addWidget(label("快捷预设", "dim"))
        self.preset_row = HBox(spacing=8)
        right.body.addLayout(self.preset_row)

        # context
        ctx_head = HBox(spacing=8)
        ctx_head.addWidget(label("上下文长度", "muted"))
        ctx_head.addStretch(1)
        self.ctx_val = label("", "factVal")
        ctx_head.addWidget(self.ctx_val)
        right.body.addLayout(ctx_head)
        self.ctx_slider = QSlider(Qt.Orientation.Horizontal)
        self.ctx_slider.setRange(0, 1000)
        self.ctx_slider.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ctx_slider.valueChanged.connect(self._on_ctx_slider)
        right.body.addWidget(self.ctx_slider)
        self.ctx_note = label("", "dim", wrap=True)
        right.body.addWidget(self.ctx_note)

        # grid of fields
        grid = HBox(spacing=12)
        c1 = VBox(spacing=4)
        c1.addWidget(label("KV 缓存精度", "dim"))
        self.kv_combo = QComboBox()
        self.kv_combo.currentIndexChanged.connect(self._on_field_changed)
        c1.addWidget(self.kv_combo)
        grid.addLayout(c1, 1)
        c2 = VBox(spacing=4)
        c2.addWidget(label("并发会话数（max-running）", "dim"))
        self.conc_spin = QSpinBox()
        self.conc_spin.setRange(1, 8)
        self.conc_spin.valueChanged.connect(self._on_field_changed)
        c2.addWidget(self.conc_spin)
        grid.addLayout(c2, 1)
        right.body.addLayout(grid)

        grid2 = HBox(spacing=12)
        c3 = VBox(spacing=4)
        c3.addWidget(label("视觉输入", "dim"))
        self.vision_combo = QComboBox()
        for k, v in VISION_LABELS.items():
            self.vision_combo.addItem(v, k)
        self.vision_combo.currentIndexChanged.connect(self._on_field_changed)
        c3.addWidget(self.vision_combo)
        grid2.addLayout(c3, 1)
        c4 = VBox(spacing=4)
        c4.addWidget(label("KV 池", "dim"))
        self.pool_combo = QComboBox()
        for k, v in POOL_LABELS.items():
            self.pool_combo.addItem(v, k)
        self.pool_combo.currentIndexChanged.connect(self._on_field_changed)
        c4.addWidget(self.pool_combo)
        grid2.addLayout(c4, 1)
        right.body.addLayout(grid2)

        grid3 = HBox(spacing=12)
        c5 = VBox(spacing=4)
        c5.addWidget(label("模型别名（API 里使用的 model 名称）", "dim"))
        self.alias_edit = QLineEdit()
        self.alias_edit.textEdited.connect(self._on_field_changed)
        c5.addWidget(self.alias_edit)
        grid3.addLayout(c5, 1)
        c6 = VBox(spacing=4)
        c6.addWidget(label("n-gram / PLE 表读取", "dim"))
        self.ple_combo = QComboBox()
        for k, v in PLE_LABELS.items():
            self.ple_combo.addItem(v, k)
        self.ple_combo.currentIndexChanged.connect(self._on_field_changed)
        c6.addWidget(self.ple_combo)
        grid3.addLayout(c6, 1)
        right.body.addLayout(grid3)
        right.body.addStretch(1)

        # save row
        save_row = HBox(spacing=10)
        self.save_hint = label("", "dim")
        save_row.addWidget(self.save_hint, 1)
        self.save_btn = QPushButton("  保存并应用")
        self.save_btn.setObjectName("primary")
        self.save_btn.setIcon(icons.icon("save", "#ffffff", 15))
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setFixedHeight(38)
        self.save_btn.clicked.connect(self._save)
        save_row.addWidget(self.save_btn)
        right.body.addSpacing(4)
        right.body.addLayout(save_row)
        top.addWidget(right, 6)
        root.addLayout(top)

        # ---- recommendations
        rec = Card("card", (18, 16, 18, 16), 10)
        rhead2 = HBox(spacing=8)
        rhead2.addWidget(icon_label("lightbulb", tone="accent", size=16))
        rhead2.addWidget(label("推荐模型（按 16G 显存 + 48G 内存核实过体积）", "cardTitle"))
        rhead2.addStretch(1)
        rec.body.addLayout(rhead2)
        self.rec_box = VBox(spacing=8)
        rec.body.addLayout(self.rec_box)
        root.addWidget(rec)
        root.addStretch(1)

    # ------------------------------------------------------------------ helpers
    def _active_idx(self):
        draft = self.app.draft or {}
        models = draft.get("models") or []
        want = str(draft.get("start_model") or "")
        for i, m in enumerate(models):
            if str(m.get("alias") or "") == want:
                return i
        return max(0, min(self.app.active_idx, len(models) - 1))

    def _entry(self):
        draft = self.app.draft or {}
        models = draft.get("models") or []
        if not models:
            return None
        return models[self._active_idx()]

    def _profile(self, entry):
        if not entry:
            return {"kv": FALLBACK_KV, "kv_default": "nvfp4", "context_max": 1048576}
        for m in (self.app.boot or {}).get("models") or []:
            if str(m.get("path", "")).lower() == str(entry.get("model", "")).lower() and m.get("profile"):
                return m["profile"]
        name = str(entry.get("model", "")).lower()
        if "qwen4" in name:
            return {"kv": FALLBACK_KV, "kv_default": "nvfp4", "context_max": 1048576}
        if "deepseek" in name:
            return {"kv": ["fp8", "fp16"], "kv_default": "fp8", "context_max": 1048576}
        if "gemma" in name:
            return {"kv": ["fp16", "fp8"], "kv_default": "fp16", "context_max": 262144}
        return {"kv": FALLBACK_KV, "kv_default": "fp16", "context_max": 262144}

    # ------------------------------------------------------------------ build model list & presets
    def rebuild(self):
        self._loading = True
        # model rows
        while self.model_box.count():
            item = self.model_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        draft = self.app.draft or {}
        models = draft.get("models") or []
        cur_idx = self._active_idx()
        if not models:
            self.model_box.addWidget(label("还没有配置模型。去「设置」里检查模型目录，或点右上角重新扫描。", "muted", wrap=True))
        for i, m in enumerate(models):
            row = QFrame()
            row.setObjectName("innerBox")
            active = i == cur_idx
            if active:
                row.setStyleSheet(f"QFrame#innerBox {{ background:{rgba(theme.C['accent_soft'], theme.C['accent_soft_a'])}; border:1px solid {rgba(theme.C['accent'], 0.45)}; border-radius:12px; }}")
            h = HBox(row, (12, 10, 12, 10), 10)
            radio = QLabel()
            radio.setFixedSize(16, 16)
            if active:
                radio.setStyleSheet(f"background:{theme.C['accent']}; border-radius:8px; border:4px solid {rgba(theme.C['accent'], 0.25)};")
            else:
                radio.setStyleSheet(f"background:transparent; border:1.5px solid {rgba(theme.C['text3'], 0.7)}; border-radius:8px;")
            h.addWidget(radio)
            col = VBox(spacing=1)
            alias = m.get("alias") or "—"
            col.addWidget(label(alias, "factVal"))
            fname = str(m.get("model") or "").replace("\\", "/").split("/")[-1]
            col.addWidget(label(fname, "dim"))
            h.addLayout(col, 1)
            ms = self.app.model_status(alias)
            tone = {"ok": "ok", "warn": "warn", "info": "info"}.get(ms.get("tone") or "", "plain")
            h.addWidget(Tag(ms.get("text") or "待启动", tone))
            btn = QPushButton("当前使用" if active else "设为当前")
            btn.setObjectName("pillBtn")
            btn.setEnabled(not active)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _=False, idx=i: self._select(idx))
            h.addWidget(btn)
            self.model_box.addWidget(row)
        # presets
        while self.preset_row.count():
            item = self.preset_row.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        for p in (self.app.boot or {}).get("presets") or []:
            b = QPushButton(f"{p.get('name')} · {p.get('badge')}")
            b.setObjectName("pillBtn")
            b.setToolTip(p.get("desc") or "")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, ctx=int(p.get("context") or 0): self._apply_preset(ctx))
            self.preset_row.addWidget(b)
        self.preset_row.addStretch(1)
        # recommendations
        while self.rec_box.count():
            item = self.rec_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
        lvl_meta = {"fits": ("16G 可跑", "ok"), "tight": ("16G 可试（偏紧）", "warn"), "no": ("16G 放不下", "danger")}
        for r in (self.app.boot or {}).get("recommended") or []:
            row = QFrame()
            row.setObjectName("innerBox")
            v = VBox(row, (13, 10, 13, 10), 4)
            h1 = HBox(spacing=8)
            h1.addWidget(label(r.get("name") or "", "factVal"))
            if r.get("tag"):
                h1.addWidget(Tag(r.get("tag"), "accent"))
            h1.addStretch(1)
            lt, ltone = lvl_meta.get(r.get("level") or "", ("", "plain"))
            if lt:
                h1.addWidget(Tag(lt, ltone))
            h1.addWidget(Tag(r.get("size") or "", "plain"))
            v.addLayout(h1)
            if r.get("spec"):
                v.addWidget(label(r.get("spec"), "dim", wrap=True))
            if r.get("fit"):
                v.addWidget(label(r.get("fit"), "muted", wrap=True))
            if r.get("note"):
                v.addWidget(label(r.get("note"), "dim", wrap=True))
            self.rec_box.addWidget(row)
        self._load_entry()
        self._loading = False

    def _select(self, idx):
        self.app.active_idx = idx
        self.app.save_ui_state()
        draft = copy.deepcopy(self.app.draft or {})
        models = draft.get("models") or []
        if 0 <= idx < len(models):
            alias = str(models[idx].get("alias") or "")
            if alias and draft.get("start_model") != alias:
                draft["start_model"] = alias
                self.app.draft = copy.deepcopy(draft)
                self.app.post_draft(draft, on_done=lambda _r: None,
                                    on_fail=lambda m: self.app.toast(f"保存失败：{m}", "error"))
        self.rebuild()
        self.app.on_draft_changed()

    # ------------------------------------------------------------------ load / edit
    def _load_entry(self):
        self._loading = True
        entry = self._entry()
        if not entry:
            self.save_btn.setEnabled(False)
            self._loading = False
            return
        self.save_btn.setEnabled(True)
        prof = self._profile(entry)
        self.active_tag.setText(f"当前：{entry.get('alias') or '—'}")
        self.alias_edit.setText(entry.get("alias") or "")
        # kv
        self.kv_combo.clear()
        kvs = list(prof.get("kv") or FALLBACK_KV)
        cur_kv = str(entry.get("kv") or prof.get("kv_default") or kvs[0]).lower()
        if cur_kv not in kvs:
            kvs.insert(0, cur_kv)
        for k in kvs:
            self.kv_combo.addItem(KV_LABELS.get(k, k.upper()), k)
        self.kv_combo.setCurrentIndex(kvs.index(cur_kv))
        # context
        ctx_max = int(prof.get("context_max") or 1048576)
        ctx = int(entry.get("max_context") or 262144)
        self.ctx_slider.setRange(0, 1000)
        self.ctx_slider.setValue(self._ctx_to_slider(ctx, ctx_max))
        self.ctx_val.setText(f"{ctx:,} tokens（{api.fmt_ctx(ctx)}）")
        self.ctx_note.setText(f"该模型最大支持 {api.fmt_ctx(ctx_max)}（{ctx_max:,}）；长上下文更吃显存/内存，改完建议先去「内存预检」算一算。")
        # others
        self.conc_spin.setValue(int(entry.get("max_running") or 1))
        has_vision = bool(prof.get("vision", True))
        self.vision_combo.setEnabled(has_vision)
        self.vision_combo.setToolTip("" if has_vision else "该模型包不含视觉编码器（vision/mmproj），只能文本输入")
        idx = self.vision_combo.findData(str(entry.get("vision") or ("dynamic" if has_vision else "off")))
        self.vision_combo.setCurrentIndex(idx if idx >= 0 else self.vision_combo.findData("off"))
        idx = self.pool_combo.findData(str(entry.get("kv_pool") or "on"))
        self.pool_combo.setCurrentIndex(idx if idx >= 0 else 0)
        has_ple = bool(prof.get("ple", False))
        self.ple_combo.setEnabled(has_ple)
        self.ple_combo.setToolTip("" if has_ple else "该模型没有 n-gram 表，不接受 --ple-io 参数")
        idx = self.ple_combo.findData(str(entry.get("ple_io") or "direct"))
        self.ple_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self._loading = False

    def _ctx_to_slider(self, ctx, ctx_max):
        import math
        lo = 4096.0
        hi = float(max(ctx_max, lo * 2))
        ctx = max(lo, min(hi, float(ctx)))
        t = math.log(ctx / lo) / math.log(hi / lo)
        return int(round(max(0.0, min(1.0, t)) * 1000))

    def _slider_to_ctx(self, t, ctx_max):
        lo = 4096.0
        hi = float(max(ctx_max, lo * 2))
        v = lo * ((hi / lo) ** (t / 1000.0))
        # round to 1024 tokens (or 4096 for large)
        step = 1024 if v < 65536 else 4096
        v = int(round(v / step) * step)
        return max(4096, min(int(ctx_max), v))

    def _on_ctx_slider(self, value):
        if self._loading:
            return
        entry = self._entry()
        if not entry:
            return
        prof = self._profile(entry)
        ctx_max = int(prof.get("context_max") or 1048576)
        ctx = self._slider_to_ctx(value, ctx_max)
        entry["max_context"] = ctx
        self.ctx_val.setText(f"{ctx:,} tokens（{api.fmt_ctx(ctx)}）")
        self._mark_dirty()

    def _apply_preset(self, ctx):
        entry = self._entry()
        if not entry or not ctx:
            return
        prof = self._profile(entry)
        ctx_max = int(prof.get("context_max") or 1048576)
        entry["max_context"] = min(int(ctx), ctx_max)
        self._load_entry()
        self._mark_dirty()

    def _on_field_changed(self, *args):
        if self._loading:
            return
        entry = self._entry()
        if not entry:
            return
        entry["alias"] = self.alias_edit.text().strip() or entry.get("alias") or "model"
        entry["kv"] = self.kv_combo.currentData() or entry.get("kv")
        entry["max_running"] = int(self.conc_spin.value())
        prof = self._profile(entry)
        entry["vision"] = (self.vision_combo.currentData() or "off") if prof.get("vision", True) else "off"
        entry["kv_pool"] = self.pool_combo.currentData() or entry.get("kv_pool")
        entry["ple_io"] = (self.ple_combo.currentData() or "direct") if prof.get("ple", False) else ""
        self._mark_dirty()

    def _mark_dirty(self):
        self.save_hint.setText("有未保存的修改，点右侧「保存并应用」写入配置。")

    # ------------------------------------------------------------------ save
    def _save(self):
        draft = copy.deepcopy(self.app.draft or {})
        self.app.draft = draft
        self.save_btn.setEnabled(False)
        self.save_hint.setText("正在保存…")
        self.app.post_draft(draft, on_done=self._saved, on_fail=self._save_failed)

    def _saved(self, res):
        self.save_btn.setEnabled(True)
        if not res.get("ok"):
            self.save_hint.setText("")
            self.app.toast(res.get("message") or "保存失败", "error")
            return
        self.app.draft = res.get("draft") or self.app.draft
        self.save_hint.setText("已保存。")
        state = ((self.app.status or {}).get("service") or {}).get("state", "stopped")
        if state in ("ready", "external"):
            self.app.toast("配置已保存。重启服务后生效（总览页点「重启」即可）。", "ok")
        else:
            self.app.toast("配置已保存，下次启动服务时生效。", "ok")
        self.rebuild()

    def _save_failed(self, msg):
        self.save_btn.setEnabled(True)
        self.save_hint.setText("")
        self.app.toast(f"保存失败：{msg}", "error")

    # ------------------------------------------------------------------ refresh from app
    def refresh(self):
        # rebuild rows only when alias/status changed; lightweight: rebuild list statuses in place is complex,
        # so rebuild when draft/boot identity changes.
        sig = (id(self.app.draft), self.app.active_idx, str((self.app.draft or {}).get("start_model") or ""), tuple(
            (m.get("alias"), self.app.model_status(m.get("alias")).get("raw")) for m in (self.app.draft or {}).get("models") or []
        ))
        if sig != getattr(self, "_sig", None):
            self._sig = sig
            # keep unsaved edits: only rebuild if not dirty
            if "未保存" not in self.save_hint.text():
                self.rebuild()
