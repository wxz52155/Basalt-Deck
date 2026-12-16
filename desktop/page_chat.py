"""对话测试 page: native chat bubbles with streaming output, reasoning box, stats and local history."""
import html
import json
import re
import time
import uuid

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFrame, QHBoxLayout, QLabel, QListWidget,
                               QListWidgetItem, QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy, QSpinBox,
                               QVBoxLayout, QWidget)

import api
import icons
import theme
from theme import qc, rgba
from ui_kit import Card, HBox, Tag, VBox, icon_label, label


def md_to_html(text):
    """Tiny markdown renderer: fenced code, headings, bold, inline code, lists, line breaks."""
    if not text:
        return ""
    src = str(text).replace("\r\n", "\n")
    blocks = []
    parts = re.split(r"```", src)
    for i, part in enumerate(parts):
        if i % 2 == 1:
            code = part
            if "\n" in code:
                first, rest = code.split("\n", 1)
                if first.strip() and len(first.strip()) < 24 and " " not in first.strip():
                    code = rest
            blocks.append("<pre style='background:rgba(127,127,127,0.12); border-radius:8px; padding:8px; white-space:pre-wrap;'>"
                          f"<code>{html.escape(code.strip())}</code></pre>")
        else:
            esc = html.escape(part)
            esc = re.sub(r"`([^`\n]+)`", r"<code style='background:rgba(127,127,127,0.16); padding:1px 4px; border-radius:4px;'>\1</code>", esc)
            esc = re.sub(r"\*\*([^*\n]+)\*\*", r"<b>\1</b>", esc)
            esc = re.sub(r"(?m)^###\s+(.+)$", r"<b style='font-size:14px;'>\1</b>", esc)
            esc = re.sub(r"(?m)^##\s+(.+)$", r"<b style='font-size:15px;'>\1</b>", esc)
            esc = re.sub(r"(?m)^#\s+(.+)$", r"<b style='font-size:16px;'>\1</b>", esc)
            esc = re.sub(r"(?m)^\s*[-*]\s+(.+)$", r"• \1", esc)
            esc = esc.replace("\n", "<br>")
            blocks.append(esc)
    return "".join(blocks)


class ChatInput(QPlainTextEdit):
    sendRequested = Signal()

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (ev.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self.sendRequested.emit()
            return
        super().keyPressEvent(ev)


class Bubble(QFrame):
    """One chat message (user right-aligned, assistant left-aligned with reasoning/stats)."""

    def __init__(self, role):
        super().__init__()
        self.role = role
        self.setObjectName("chatBubbleUser" if role == "user" else "chatBubbleBot")
        self.setMaximumWidth(760)
        self.v = VBox(self, (12, 9, 12, 9), 5)
        self.reason_label = None
        self.reason_box = None
        if role == "assistant":
            self.reason_box = QFrame()
            self.reason_box.setObjectName("innerBox")
            rv = VBox(self.reason_box, (10, 7, 10, 7), 3)
            self.reason_title = label("思考过程", "dim")
            rv.addWidget(self.reason_title)
            self.reason_label = label("", "muted", wrap=True)
            self.reason_label.setTextFormat(Qt.TextFormat.RichText)
            self.reason_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            rv.addWidget(self.reason_label)
            self.reason_box.hide()
            self.v.addWidget(self.reason_box)
        self.content = label("", "muted", wrap=True)
        self.content.setTextFormat(Qt.TextFormat.RichText)
        self.content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.content.setStyleSheet(f"color:{theme.C['text']}; font-size:13px;")
        self.v.addWidget(self.content)
        self.stats = label("", "dim", wrap=True)
        self.stats.hide()
        self.v.addWidget(self.stats)

    def update_msg(self, msg):
        if self.role == "user":
            self.content.setText(md_to_html(msg.get("content") or ""))
            return
        reasoning = msg.get("reasoning") or ""
        if reasoning:
            self.reason_box.show()
            self.reason_label.setText(md_to_html(reasoning))
        else:
            self.reason_box.hide()
        content = msg.get("content") or ""
        if not content and msg.get("pending"):
            content = "正在思考…"
        if msg.get("error"):
            self.content.setText(f"<span style='color:{theme.C['danger_text']}'>⚠ {html.escape(str(msg.get('error')))}</span>")
        else:
            self.content.setText(md_to_html(content))
        st = msg.get("stats") or {}
        bits = []
        if msg.get("stopped"):
            bits.append("已停止生成")
        if st.get("tokens") is not None:
            bits.append(f"{int(st['tokens']):,} tokens")
        if st.get("tok_s"):
            bits.append(f"{float(st['tok_s']):.0f} tok/s")
        if st.get("ttft") is not None:
            bits.append(f"首字 {float(st['ttft']):.2f} s")
        if st.get("elapsed") is not None:
            bits.append(f"用时 {float(st['elapsed']):.1f} s")
        if msg.get("pending"):
            bits.append("生成中…")
        self.stats.setText(" · ".join(bits))
        self.stats.setVisible(bool(bits))


class ChatPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.store = app.chat_store
        self.worker = None
        self._pending_msg = None
        self._bubble = None
        self._stream_t0 = 0.0
        self._first_chunk_at = None
        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(80)
        self._render_timer.timeout.connect(self._render_pending)
        self._build()
        self._load_store_into_ui()

    # ------------------------------------------------------------------ build
    def _build(self):
        outer = VBox(self, (0, 0, 0, 0), 0)
        shell = QFrame()
        shell.setObjectName("card")
        shell.setMinimumHeight(560)
        hl = HBox(shell, (0, 0, 0, 0), 0)
        # ---- left: conversation list
        side = QFrame()
        side.setObjectName("chatSide")
        side.setFixedWidth(224)
        sv = VBox(side, (12, 14, 12, 12), 8)
        self.new_btn = QPushButton("  新对话")
        self.new_btn.setObjectName("primary")
        self.new_btn.setIcon(icons.icon("plus", "#ffffff", 15))
        self.new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_btn.setFixedHeight(36)
        self.new_btn.clicked.connect(self._new_chat)
        sv.addWidget(self.new_btn)
        self.chat_list = QListWidget()
        self.chat_list.setStyleSheet("QListWidget::item { padding: 8px 9px; }")
        self.chat_list.currentRowChanged.connect(self._on_pick_chat)
        sv.addWidget(self.chat_list, 1)
        del_btn = QPushButton("删除当前对话")
        del_btn.setObjectName("ghost")
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.clicked.connect(self._delete_chat)
        sv.addWidget(del_btn)
        sv.addWidget(label("对话仅保存在此电脑", "dim"))
        hl.addWidget(side)
        # ---- right: chat main
        main = QFrame()
        main.setObjectName("chatMain")
        mv = VBox(main, (0, 0, 0, 0), 0)
        head = QFrame()
        head.setObjectName("chatHead")
        hh = HBox(head, (18, 12, 18, 12), 10)
        tcol = VBox(spacing=1)
        tcol.addWidget(label("对话测试", "cardTitle"))
        self.sub = label("", "cardSub")
        tcol.addWidget(self.sub)
        hh.addLayout(tcol, 1)
        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(150)
        self.model_combo.currentIndexChanged.connect(self._update_hint)
        self.effort_combo = QComboBox()
        for v, t in (("default", "思考：默认"), ("none", "思考：关闭"), ("low", "思考：低"), ("medium", "思考：中"), ("high", "思考：高"), ("max", "思考：最高")):
            self.effort_combo.addItem(t, v)
        self.effort_combo.currentIndexChanged.connect(self._update_hint)
        hh.addWidget(self.model_combo)
        hh.addWidget(self.effort_combo)
        mv.addWidget(head)
        # messages scroll
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("QScrollArea { background: transparent; }")
        self.msg_host = QWidget()
        self.msg_host.setStyleSheet("background: transparent;")
        self.msg_box = VBox(self.msg_host, (20, 16, 20, 16), 12)
        self.msg_box.addStretch(1)
        self.scroll.setWidget(self.msg_host)
        mv.addWidget(self.scroll, 1)
        # composer
        comp_wrap = QWidget()
        cw = VBox(comp_wrap, (18, 10, 18, 12), 6)
        composer = QFrame()
        composer.setObjectName("composer")
        cv = VBox(composer, (12, 10, 12, 10), 8)
        self.input = ChatInput()
        self.input.setPlaceholderText("给模型发消息…  Enter 发送，Shift+Enter 换行")
        self.input.setFixedHeight(66)
        self.input.setStyleSheet("QPlainTextEdit { background: transparent; border: 0; padding: 2px; }")
        self.input.sendRequested.connect(self._send)
        self.input.textChanged.connect(self._auto_grow)
        cv.addWidget(self.input)
        row = HBox(spacing=10)
        self.temp_spin = QDoubleSpinBox()
        self.temp_spin.setRange(0.0, 2.0)
        self.temp_spin.setSingleStep(0.1)
        self.temp_spin.setValue(0.7)
        self.temp_spin.setFixedWidth(72)
        self.max_spin = QSpinBox()
        self.max_spin.setRange(16, 32768)
        self.max_spin.setSingleStep(64)
        self.max_spin.setValue(2048)
        self.max_spin.setFixedWidth(96)
        self.stream_chk = QCheckBox("流式输出")
        self.stream_chk.setChecked(True)
        row.addWidget(label("温度", "dim"))
        row.addWidget(self.temp_spin)
        row.addSpacing(6)
        row.addWidget(label("最大输出", "dim"))
        row.addWidget(self.max_spin)
        row.addSpacing(6)
        row.addWidget(self.stream_chk)
        row.addStretch(1)
        self.send_btn = QPushButton("  发送")
        self.send_btn.setObjectName("primary")
        self.send_btn.setIcon(icons.icon("send", "#ffffff", 15))
        self.send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_btn.setFixedHeight(36)
        self.send_btn.setMinimumWidth(104)
        self.send_btn.clicked.connect(self._on_send_clicked)
        row.addWidget(self.send_btn)
        cv.addLayout(row)
        cw.addWidget(composer)
        self.hint = label("", "dim", wrap=True)
        cw.addWidget(self.hint)
        mv.addWidget(comp_wrap)
        hl.addWidget(main, 1)
        outer.addWidget(shell, 1)

    # ------------------------------------------------------------------ store
    def _chats(self):
        return self.store.setdefault("chats", [])

    def active_chat(self):
        chats = self._chats()
        if not chats:
            return self._new_chat(render=False)
        cid = self.store.get("activeId")
        for c in chats:
            if c.get("id") == cid:
                return c
        self.store["activeId"] = chats[0]["id"]
        return chats[0]

    def _new_chat(self, render=True):
        chat = {"id": uuid.uuid4().hex[:10], "title": "新对话", "updatedAt": time.time(), "messages": []}
        self._chats().insert(0, chat)
        self.store["activeId"] = chat["id"]
        self.app.save_chats()
        if render:
            self._load_store_into_ui()
            self.input.setFocus()
        return chat

    def _delete_chat(self):
        if self._is_streaming():
            self.app.toast("正在生成中，先停止再删除。", "warn")
            return
        chats = self._chats()
        cid = self.store.get("activeId")
        self.store["chats"] = [c for c in chats if c.get("id") != cid]
        self.store["activeId"] = self.store["chats"][0]["id"] if self.store["chats"] else None
        self.app.save_chats()
        self._load_store_into_ui()

    def _load_store_into_ui(self):
        self.chat_list.blockSignals(True)
        self.chat_list.clear()
        active = self.active_chat()
        for c in self._chats():
            item = QListWidgetItem(c.get("title") or "新对话")
            item.setData(Qt.ItemDataRole.UserRole, c.get("id"))
            self.chat_list.addItem(item)
            if c.get("id") == active.get("id"):
                self.chat_list.setCurrentItem(item)
        self.chat_list.blockSignals(False)
        self._render_messages()

    def _on_pick_chat(self, row):
        if row < 0:
            return
        item = self.chat_list.item(row)
        cid = item.data(Qt.ItemDataRole.UserRole) if item else None
        if cid and cid != self.store.get("activeId"):
            if self._is_streaming():
                self.app.toast("正在生成中，先停止再切换对话。", "warn")
                self._load_store_into_ui()
                return
            self.store["activeId"] = cid
            self.app.save_chats()
            self._render_messages()

    # ------------------------------------------------------------------ rendering
    def _clear_messages(self):
        while self.msg_box.count() > 1:
            item = self.msg_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _make_row(self, msg):
        bubble = Bubble(msg.get("role") or "assistant")
        bubble.update_msg(msg)
        row = QWidget()
        h = HBox(row, (0, 0, 0, 0), 0)
        if msg.get("role") == "user":
            h.addStretch(1)
            h.addWidget(bubble)
        else:
            h.addWidget(bubble)
            h.addStretch(1)
        return row, bubble

    def _render_messages(self):
        self._clear_messages()
        chat = self.active_chat()
        msgs = chat.get("messages") or []
        if not msgs:
            self._render_welcome()
            return
        for m in msgs:
            row, _ = self._make_row(m)
            self.msg_box.insertWidget(self.msg_box.count() - 1, row)
        QTimer.singleShot(40, self._scroll_bottom)

    def _render_welcome(self):
        holder = QWidget()
        v = VBox(holder, (20, 40, 20, 20), 10)
        mark = QLabel()
        mark.setFixedSize(58, 58)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setStyleSheet(f"background:{rgba(theme.C['accent'], 0.13)}; border:1px solid {rgba(theme.C['accent'], 0.32)}; border-radius:17px;")
        mark.setPixmap(icons.render_pixmap("chat", theme.C["accent"], size=26))
        v.addWidget(mark, 0, Qt.AlignmentFlag.AlignHCenter)
        t = label("开始对话", "cardTitle")
        t.setStyleSheet("font-size:20px;")
        v.addWidget(t, 0, Qt.AlignmentFlag.AlignHCenter)
        sub = label("直接在本地和模型聊天，回复会实时流式显示，速度统计同步到总览页。", "muted", wrap=True)
        sub.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        v.addWidget(sub, 0, Qt.AlignmentFlag.AlignHCenter)
        prompts = VBox(spacing=8)
        for p in ("用三句话解释一下 MoE 模型为什么适合 16G 显存", "帮我写一个 Python 脚本，统计目录下每种文件的大小", "把这段话润色得更简洁：我们今天主要讨论了下一阶段的计划"):
            b = QPushButton("  " + p)
            b.setObjectName("outline")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(40)
            b.setFixedWidth(520)
            b.setStyleSheet("text-align:left; padding:6px 14px; font-size:12.5px; font-weight:500;")
            b.clicked.connect(lambda _=False, text=p: (self.input.setPlainText(text), self.input.setFocus()))
            prompts.addWidget(b, 0, Qt.AlignmentFlag.AlignHCenter)
        v.addSpacing(8)
        v.addLayout(prompts)
        self.msg_box.insertWidget(self.msg_box.count() - 1, holder)

    def _scroll_bottom(self):
        bar = self.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    # ------------------------------------------------------------------ send / stream
    def _is_streaming(self):
        return bool(self.worker and self.worker.isRunning())

    def _on_send_clicked(self):
        if self._is_streaming():
            self._stop()
        else:
            self._send()

    def _auto_grow(self):
        doc_h = self.input.document().size().height()
        self.input.setFixedHeight(int(max(66, min(150, doc_h + 18))))

    def _selected_model(self):
        data = self.model_combo.currentData()
        if data:
            return str(data)
        svc = ((self.app.status or {}).get("service") or {})
        return svc.get("model") or ""

    def _send(self):
        if self._is_streaming():
            return
        text = self.input.toPlainText().strip()
        if not text:
            return
        if not self.app.is_operational():
            self.app.toast("服务未就绪，先在总览页启动服务。", "warn")
            return
        chat = self.active_chat()
        if chat.get("title") in ("", "新对话"):
            chat["title"] = (text[:16] + "…") if len(text) > 16 else text
        chat.setdefault("messages", []).append({"role": "user", "content": text})
        assistant = {"role": "assistant", "content": "", "reasoning": "", "pending": True, "stats": {}}
        chat["messages"].append(assistant)
        chat["updatedAt"] = time.time()
        self._pending_msg = assistant
        self.input.clear()
        self._load_store_into_ui()
        # remember the bubble for the pending message
        self._bubble = None
        rows = [self.msg_box.itemAt(i).widget() for i in range(self.msg_box.count() - 1)]
        if rows:
            last = rows[-1]
            if last is not None:
                self._bubble = last.findChild(Bubble)
        # payload: prior turns (skip pending / errored assistants)
        history = []
        for m in chat["messages"]:
            if m is assistant or m.get("pending") or m.get("error"):
                continue
            c = m.get("content") or ""
            if c:
                history.append({"role": m.get("role"), "content": c})
        effort = self.effort_combo.currentData() or "default"
        payload = {
            "model": self._selected_model(),
            "messages": history,
            "stream": bool(self.stream_chk.isChecked()),
            "max_tokens": int(self.max_spin.value()),
            "temperature": float(self.temp_spin.value()),
        }
        if effort and effort != "default":
            payload["reasoning_effort"] = effort
        self._stream_t0 = time.time()
        self._first_chunk_at = None
        self.worker = api.ChatWorker(payload)
        self.worker.chunk.connect(self._on_chunk)
        self.worker.usage.connect(self._on_usage)
        self.worker.done.connect(self._on_done)
        self.worker.failed.connect(self._on_failed)
        self._set_sending_ui(True)
        self.worker.start()
        QTimer.singleShot(60, self._scroll_bottom)

    def _set_sending_ui(self, sending):
        if sending:
            self.send_btn.setText("  停止生成")
            self.send_btn.setObjectName("danger")
            self.send_btn.setIcon(icons.icon("stop", theme.C["danger_text"], 14))
        else:
            self.send_btn.setText("  发送")
            self.send_btn.setObjectName("primary")
            self.send_btn.setIcon(icons.icon("send", "#ffffff", 15))
        self.send_btn.style().unpolish(self.send_btn)
        self.send_btn.style().polish(self.send_btn)
        self.model_combo.setEnabled(not sending)
        self.effort_combo.setEnabled(not sending)
        self._update_hint()

    def _on_chunk(self, reasoning, content):
        msg = self._pending_msg
        if msg is None:
            return
        if self._first_chunk_at is None:
            self._first_chunk_at = time.time()
        if reasoning:
            msg["reasoning"] = (msg.get("reasoning") or "") + reasoning
        if content:
            msg["content"] = (msg.get("content") or "") + content
        if not self._render_timer.isActive():
            self._render_timer.start()

    def _render_pending(self):
        msg = self._pending_msg
        if msg is None:
            return
        msg.setdefault("stats", {})["elapsed"] = round(time.time() - self._stream_t0, 1)
        if self._bubble is not None:
            self._bubble.update_msg(msg)
        bar = self.scroll.verticalScrollBar()
        if bar.maximum() - bar.value() < 120:
            self._scroll_bottom()

    def _on_usage(self, info):
        msg = self._pending_msg
        if msg is None:
            return
        usage = (info or {}).get("usage") or {}
        timings = (info or {}).get("timings") or {}
        st = msg.setdefault("stats", {})
        if usage.get("completion_tokens") is not None:
            st["tokens"] = usage.get("completion_tokens")
        if timings.get("predicted_per_second") is not None:
            st["tok_s"] = timings.get("predicted_per_second")
        if self._first_chunk_at is not None:
            st["ttft"] = round(max(0.0, self._first_chunk_at - self._stream_t0), 2)

    def _finish_pending(self, stopped=False, error=None):
        msg = self._pending_msg
        if msg is None:
            return
        msg["pending"] = False
        if error:
            msg["error"] = error
        if stopped:
            msg["stopped"] = True
            if not msg.get("content") and not msg.get("reasoning"):
                msg["content"] = "（已停止生成）"
        if not msg.get("content") and not msg.get("reasoning") and not error:
            msg["content"] = "（模型没有返回内容）"
        msg.setdefault("stats", {})["elapsed"] = round(time.time() - self._stream_t0, 1)
        if self._bubble is not None:
            self._bubble.update_msg(msg)
        self._pending_msg = None
        self._bubble = None
        self._set_sending_ui(False)
        chat = self.active_chat()
        chat["updatedAt"] = time.time()
        self.app.save_chats()
        self._refresh_list_titles()
        self._update_hint()

    def _on_done(self):
        self._finish_pending()

    def _on_failed(self, msg):
        self._finish_pending(error=msg)

    def _stop(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(1500)
        self._finish_pending(stopped=True)

    def _refresh_list_titles(self):
        row = self.chat_list.currentRow()
        chat = self.active_chat()
        if 0 <= row < self.chat_list.count():
            self.chat_list.item(row).setText(chat.get("title") or "新对话")

    # ------------------------------------------------------------------ header / hint
    def _update_hint(self):
        if self._is_streaming():
            self.hint.setText("正在生成… 可以点「停止生成」中断。")
            return
        if not self.app.is_operational():
            self.hint.setText("服务未就绪 · 先在总览页启动服务")
            return
        effort = self.effort_combo.currentData() or "default"
        eff_txt = {"default": "思考强度跟随模型默认", "none": "已关闭思考（回复更快）"}.get(effort, f"思考强度 {effort}")
        self.hint.setText(f"当前请求模型：{self._selected_model()} · {eff_txt} · Enter 发送，Shift+Enter 换行")

    def refresh(self):
        # model combo options from server models / draft entries
        st = self.app.status or {}
        op = self.app.is_operational()
        svc = st.get("service") or {}
        options = []
        for m in st.get("models") or []:
            if m.get("id"):
                options.append((m.get("id"), m.get("id")))
        if not options:
            for m in (self.app.draft or {}).get("models") or []:
                if m.get("alias"):
                    options.append((m.get("alias"), m.get("alias")))
        if not options and svc.get("model"):
            options.append((svc.get("model"), svc.get("model")))
        cur = self.model_combo.currentData()
        sig = tuple(options)
        if sig != getattr(self, "_model_sig", None):
            self._model_sig = sig
            self.model_combo.blockSignals(True)
            self.model_combo.clear()
            for val, text in options:
                self.model_combo.addItem(text, val)
            if cur:
                idx = self.model_combo.findData(cur)
                if idx >= 0:
                    self.model_combo.setCurrentIndex(idx)
            self.model_combo.blockSignals(False)
        # header subtitle with speed
        if op:
            sp = api.compute_speed(st, self.app.speed_memory)
            suffix = ""
            if sp.get("generating"):
                suffix = f" · 实时 {round(sp['live_tok'])} tok/s"
            elif sp.get("last"):
                suffix = f" · 上次 {round(sp['last']['tok_s'])} tok/s" + (f"（平均 {round(sp['avg'])}）" if sp.get("avg") else "")
            self.sub.setText(f"服务在线 · {svc.get('model') or self._selected_model()}{suffix}")
        else:
            self.sub.setText("服务未就绪 · 启动后即可开聊")
        self._update_hint()

    def shutdown(self):
        try:
            if self.worker and self.worker.isRunning():
                self.worker.cancel()
                self.worker.wait(800)
        except Exception:
            pass
