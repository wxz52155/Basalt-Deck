"""Reusable native widgets: cards, KPI tiles, speed panel, sparkline, throughput chart, orb, pills, toasts."""
import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (QBrush, QColor, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen,
                           QRadialGradient)
from PySide6.QtWidgets import (QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QVBoxLayout, QWidget)

import icons
import theme
from theme import qc, rgba


# --------------------------------------------------------------------------- layout helpers
def VBox(parent=None, margins=(0, 0, 0, 0), spacing=8):
    lay = QVBoxLayout(parent) if parent is not None else QVBoxLayout()
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    return lay


def HBox(parent=None, margins=(0, 0, 0, 0), spacing=8):
    lay = QHBoxLayout(parent) if parent is not None else QHBoxLayout()
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    return lay


def label(text="", obj=None, wrap=False, selectable=False):
    lb = QLabel(text)
    if obj:
        lb.setObjectName(obj)
    if wrap:
        lb.setWordWrap(True)
    if selectable:
        lb.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return lb


def icon_label(name, color=None, size=16, tone=None):
    lb = QLabel()
    col = color or (theme.C.get(tone, theme.C["text2"]) if tone else theme.C["text2"])
    lb.setPixmap(icons.render_pixmap(name, col, size=size))
    lb.setFixedSize(size + 2, size + 2)
    lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
    return lb


def icon_button(name, tooltip="", size=16, obj="iconBtn"):
    b = QPushButton()
    b.setObjectName(obj)
    b.setIcon(icons.icon(name, theme.C["text2"], size=size))
    b.setIconSize(QSize(size, size))
    b.setFixedSize(36, 36)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if tooltip:
        b.setToolTip(tooltip)
    return b


def refresh_icons(root):
    """Re-render cached icon colors after a theme switch."""
    icons._cache.clear()


class ElidedLabel(QLabel):
    """Single-line label that elides with … to its current width (full text in tooltip)."""

    def __init__(self, text=""):
        super().__init__()
        self._full = ""
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.set_full_text(text)

    def set_full_text(self, text):
        self._full = str(text or "")
        self.setToolTip(self._full)
        self._apply()

    def full_text(self):
        return self._full

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._apply()

    def _apply(self):
        w = max(12, self.width() - 2)
        elided = self.fontMetrics().elidedText(self._full, Qt.TextElideMode.ElideRight, w)
        if elided != super().text():
            super().setText(elided)


class Card(QFrame):
    def __init__(self, obj="card", margins=(18, 16, 18, 16), spacing=10):
        super().__init__()
        self.setObjectName(obj)
        self.body = VBox(self, margins, spacing)


class Tag(QLabel):
    TONES = {"ok": "tagOk", "warn": "tagWarn", "accent": "tagAccent", "danger": "tagDanger", "info": "tagInfo", "violet": "tagViolet", "plain": "tagPlain"}

    def __init__(self, text="", tone="plain"):
        super().__init__(text)
        self.set_tone(tone)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)

    def set_tone(self, tone):
        self.setObjectName(self.TONES.get(tone, "tagPlain"))
        self.style().unpolish(self)
        self.style().polish(self)


# --------------------------------------------------------------------------- status pill
class Pill(QFrame):
    def __init__(self, text="", tone="idle"):
        super().__init__()
        self.setObjectName("servicePill")
        lay = HBox(self, (11, 0, 12, 0), 7)
        self.setFixedHeight(34)
        self.dot = QLabel()
        self.dot.setFixedSize(8, 8)
        self.txt = label(text, "servicePillText")
        lay.addWidget(self.dot)
        lay.addWidget(self.txt)
        self.set_tone(tone)

    def set_tone(self, tone):
        c = theme.C
        colors = {"ok": c["ok"], "warn": c["warn"], "danger": c["danger"], "info": c["info"], "idle": c["text3"]}
        col = colors.get(tone, c["text3"])
        self.dot.setStyleSheet(f"background:{col}; border-radius:4px;")
        self.txt.setStyleSheet(f"color:{col if tone != 'idle' else c['text2']}; font-size:12px; font-weight:600;")

    def set_state(self, text, tone):
        self.txt.setText(text)
        self.set_tone(tone)


# --------------------------------------------------------------------------- orb
class Orb(QWidget):
    def __init__(self, size=96):
        super().__init__()
        self.setFixedSize(size, size)
        self.tone = "idle"
        self.icon_name = "power"
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._tick)

    def set_state(self, tone, icon_name):
        self.tone = tone
        self.icon_name = icon_name
        if tone == "ok":
            if not self._timer.isActive():
                self._timer.start()
        else:
            self._timer.stop()
            self._phase = 0.0
        self.update()

    def _tick(self):
        self._phase = (self._phase + 0.02) % 1.0
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        c = theme.C
        w = self.width()
        cx, cy = w / 2.0, w / 2.0
        r = w / 2.0 - 2
        if self.tone == "ok":
            ring = qc("orb_border", c["orb_border_a"])
        elif self.tone == "warn":
            ring = qc("warn", 0.42)
        elif self.tone == "danger":
            ring = qc("danger", 0.38)
        else:
            ring = qc("text3", 0.28)
        # dashed halo
        pen = QPen(ring, 1.4)
        pen.setStyle(Qt.PenStyle.DashLine)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(cx, cy), r, r)
        # main ring (breathe when ok)
        pen2 = QPen(ring, 1.6)
        if self.tone == "ok":
            pen2.setColor(qc("orb_border", 0.35 + 0.2 * math.sin(self._phase * 2 * math.pi)))
        p.setPen(pen2)
        p.drawEllipse(QPointF(cx, cy), r - 9, r - 9)
        # orb body
        orb_r = r - 18
        grad = QRadialGradient(QPointF(cx - orb_r * 0.35, cy - orb_r * 0.42), orb_r * 1.6)
        if self.tone == "ok":
            grad.setColorAt(0.0, qc("orb_bg1"))
            grad.setColorAt(0.75, qc("orb_bg2"))
            glow = qc("ok", 0.16)
        elif self.tone == "warn":
            grad.setColorAt(0.0, QColor("#55401a"))
            grad.setColorAt(0.75, QColor("#241c0e"))
            glow = qc("warn", 0.14)
        elif self.tone == "danger":
            grad.setColorAt(0.0, QColor("#57222b"))
            grad.setColorAt(0.75, QColor("#241216"))
            glow = qc("danger", 0.14)
        else:
            grad.setColorAt(0.0, qc("orb_idle1"))
            grad.setColorAt(0.75, qc("orb_idle2"))
            glow = QColor(0, 0, 0, 0)
        if glow.alpha() > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(glow)
            p.drawEllipse(QPointF(cx, cy), orb_r + 4, orb_r + 4)
        p.setPen(QPen(ring, 1.0))
        p.setBrush(QBrush(grad))
        p.drawEllipse(QPointF(cx, cy), orb_r, orb_r)
        fg = {"ok": c["orb_fg"], "warn": "#ffd479", "danger": "#ff9ba6"}.get(self.tone, c["text2"])
        isz = int(w * 0.3)
        pm = icons.render_pixmap(self.icon_name, fg, size=isz)
        p.drawPixmap(QPointF(cx - isz / 2, cy - isz / 2), pm)
        p.end()


# --------------------------------------------------------------------------- sparkline
class Sparkline(QWidget):
    def __init__(self, height=26):
        super().__init__()
        self.vals = []
        self.color = "#38d39f"
        self.setFixedHeight(height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_values(self, vals, color=None):
        self.vals = [float(v or 0) for v in (vals or [])]
        if color:
            self.color = color
        self.update()

    def paintEvent(self, ev):
        vals = self.vals
        if len(vals) < 2:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        mx = max(1.0, max(vals))
        step = w / (len(vals) - 1)
        pts = [QPointF(i * step, h - 2 - (v / mx) * (h - 5)) for i, v in enumerate(vals)]
        line = QPainterPath()
        line.moveTo(pts[0])
        for pt in pts[1:]:
            line.lineTo(pt)
        area = QPainterPath(line)
        area.lineTo(w, h)
        area.lineTo(0, h)
        area.closeSubpath()
        col = QColor(self.color)
        fill = QColor(col)
        fill.setAlphaF(0.10)
        p.fillPath(area, fill)
        pen = QPen(col, 1.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(line)
        p.end()


# --------------------------------------------------------------------------- segmented memory bar
class MemBar(QWidget):
    def __init__(self, height=14):
        super().__init__()
        self.segments = []
        self.setFixedHeight(height)

    def set_segments(self, segments):
        self.segments = segments  # [(fraction, QColor)]
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), h / 2, h / 2)
        p.setClipPath(clip)
        p.fillRect(QRectF(0, 0, w, h), qc("panel3"))
        x = 0.0
        n = len(self.segments)
        for i, (frac, col) in enumerate(self.segments):
            frac = max(0.0, min(1.0, float(frac or 0)))
            sw = frac * w
            if sw <= 0:
                continue
            gap = 2.0 if 0 < i < n - 1 else 0.0
            p.fillRect(QRectF(x, 0, max(0.0, sw - gap), h), col)
            x += sw
        p.end()


# --------------------------------------------------------------------------- throughput chart
class ThroughputChart(QWidget):
    def __init__(self):
        super().__init__()
        self.series = {"vals": [], "mode": "empty"}
        self.setMinimumHeight(168)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_series(self, series):
        self.series = series or {"vals": [], "mode": "empty"}
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        c = theme.C
        vals = list(self.series.get("vals") or [])
        mode = self.series.get("mode", "empty")
        has = mode != "empty" and any(v > 0.01 for v in vals)
        W, H = self.width(), self.height()
        left, right, top, bottom = 8, 8, 18, 24
        inner_w = max(10, W - left - right)
        inner_h = max(10, H - top - bottom)
        mx = max(20.0, max(vals) if vals else 20.0) * 1.18

        def y_of(v):
            return top + inner_h - (max(0.0, min(mx, v)) / mx) * inner_h

        # grid
        for i, f in enumerate((0, 0.25, 0.5, 0.75, 1.0)):
            yy = top + inner_h - f * inner_h
            pen = QPen(qc("text3", 0.18 if f == 0 else 0.07), 1.0)
            if f != 0:
                pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(left, yy), QPointF(W - right, yy))

        small = theme.app_font(9)
        p.setFont(small)
        if has and vals:
            n = len(vals)
            step = inner_w / (n - 1) if n > 1 else inner_w
            pts = [QPointF(left + (i * step if n > 1 else inner_w), y_of(v)) for i, v in enumerate(vals)]
            if n > 1:
                line = QPainterPath()
                line.moveTo(pts[0])
                for pt in pts[1:]:
                    line.lineTo(pt)
                area = QPainterPath(line)
                area.lineTo(pts[-1].x(), top + inner_h)
                area.lineTo(pts[0].x(), top + inner_h)
                area.closeSubpath()
                grad = QLinearGradient(0, top, 0, top + inner_h)
                gcol = QColor(c["chart_grad"])
                gcol.setAlphaF(0.14 if mode == "history" else 0.36)
                grad.setColorAt(0, gcol)
                gcol2 = QColor(c["chart_grad"])
                gcol2.setAlphaF(0.0)
                grad.setColorAt(1, gcol2)
                p.fillPath(area, QBrush(grad))
                pen = QPen(QColor(c["chart_grad"]), 2.2)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                p.setPen(pen)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawPath(line)
            last = pts[-1]
            halo = QColor(c["chart_grad"])
            halo.setAlphaF(0.18)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(halo)
            p.drawEllipse(last, 8, 8)
            p.setBrush(QColor(c["chart_grad"]))
            p.setPen(QPen(qc("panel"), 2))
            p.drawEllipse(last, 4, 4)
            # labels
            p.setPen(qc("text3", 0.75))
            p.drawText(QRectF(left + 2, 0, 140, top - 2), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, f"{round(mx)} tok/s")
            p.setPen(qc("text3", 0.6))
            p.drawText(QRectF(W - right - 60, H - bottom + 4, 60, bottom - 4), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "现在")
            txt = f"最近 {n} 次请求" if mode == "history" else "最近 80 次采样"
            p.drawText(QRectF(left + 2, H - bottom + 4, 180, bottom - 4), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, txt)
        else:
            # empty state
            msg = "开始对话后，这里会画出实时生成速度"
            f = theme.app_font(12)
            p.setFont(f)
            fm = QFontMetrics(f)
            tw = fm.horizontalAdvance(msg)
            ic = icons.render_pixmap("activity", c["text3"], size=26)
            cx = W / 2
            p.drawPixmap(QPointF(cx - 13, H / 2 - 34), ic)
            p.setPen(qc("text3", 0.9))
            p.drawText(QRectF(0, H / 2 - 2, W, 24), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter, msg)
        p.end()


# --------------------------------------------------------------------------- speed panel (hero)
class SpeedPanel(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("speedPanel")
        self.setFixedWidth(216)
        self.setMinimumHeight(140)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.sp = None
        self.live_generated = 0
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(60)
        self._timer.timeout.connect(self._tick)

    def _tick(self):
        self._phase = (self._phase + 0.06) % 1.0
        self.update()

    def set_speed(self, sp, generated=0):
        self.sp = sp or {}
        self.live_generated = int(generated or 0)
        if self.sp.get("generating"):
            if not self._timer.isActive():
                self._timer.start()
        else:
            self._timer.stop()
            self._phase = 0.0
        self.update()

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        c = theme.C
        sp = self.sp or {}
        w, h = self.width(), self.height()
        live = bool(sp.get("generating"))
        last = sp.get("last")
        mode = "live" if live else ("last" if last else "none")
        r = 16.0
        rect = QRectF(0.5, 0.5, w - 1, h - 1)
        path = QPainterPath()
        path.addRoundedRect(rect, r, r)
        p.setClipPath(path)
        # background
        if live:
            grad = QLinearGradient(0, 0, w, h)
            grad.setColorAt(0, qc("ok", 0.12))
            grad.setColorAt(0.62, qc("panel2"))
            p.fillRect(rect, QBrush(grad))
        else:
            p.fillRect(rect, qc("panel2"))
        p.setClipping(False)
        # border
        bcol = qc("ok", 0.34) if live else qc("border", c["border_a"])
        p.setPen(QPen(bcol, 1.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
        # left accent bar
        bar_col = qc("ok") if live else (qc("accent") if last else qc("text3", 0.35))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bar_col)
        p.drawRoundedRect(QRectF(0, 14, 3, h - 28), 1.5, 1.5)

        x = 18.0
        y = 14.0
        # label row
        small = theme.app_font(11, 600)
        p.setFont(small)
        lab = "实时解码速度" if live else ("上次解码速度 · 历史记录" if sp.get("from_memory") else ("上次解码速度" if last else "解码速度"))
        lcol = qc("ok_text") if live else qc("text3")
        ic = icons.render_pixmap("zap", lcol.name(), size=13)
        p.drawPixmap(QPointF(x, y + 1), ic)
        p.setPen(lcol)
        p.drawText(QRectF(x + 18, y - 1, w - x - 24, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, lab)

        # value row
        y_val = y + 20
        big = theme.app_font(38, 800, display=True)
        p.setFont(big)
        val = "—"
        if live:
            val = str(round(float(sp.get("live_tok") or 0)))
        elif last:
            val = str(round(float(last.get("tok_s") or 0)))
        elif sp.get("avg"):
            val = str(round(float(sp.get("avg") or 0)))
        vcol = qc("ok_text") if live else (qc("text") if last else qc("text3", 0.75))
        p.setPen(vcol)
        fm = QFontMetrics(big)
        vw = fm.horizontalAdvance(val)
        p.drawText(QRectF(x, y_val, w - x - 10, 46), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, val)
        if mode != "none":
            p.setFont(theme.app_font(12, 600))
            p.setPen(qc("text3"))
            p.drawText(QRectF(x + vw + 6, y_val + 12, 60, 24), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "tok/s")

        # meta row
        y_meta = y_val + 46
        meta_font = theme.app_font(11)
        p.setFont(meta_font)
        mfm = QFontMetrics(meta_font)
        if live:
            # pulsing dot
            dot_c = qc("ok")
            pr = 3.5
            pulse = 3.5 + self._phase * 4.0
            halo = qc("ok", 0.35 * (1 - self._phase))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(halo)
            p.drawEllipse(QPointF(x + 4, y_meta + 9), pulse, pulse)
            p.setBrush(dot_c)
            p.drawEllipse(QPointF(x + 4, y_meta + 9), pr, pr)
            gen = self.live_generated
            text = "正在生成" + (f" · 本次已出 {gen:,} tokens" if gen else "")
            p.setPen(qc("ok_text"))
            p.drawText(QRectF(x + 14, y_meta, w - x - 20, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mfm.elidedText(text, Qt.TextElideMode.ElideRight, int(w - x - 24)))
        elif last:
            bits = []
            if last.get("tokens"):
                bits.append(f"{int(last['tokens']):,} tokens")
            if last.get("ttft_s") is not None:
                bits.append(f"首字 {float(last['ttft_s']):.2f} s")
            if not sp.get("from_memory") and last.get("ago") is not None:
                bits.append(from_ago(float(last["ago"])))
            p.setPen(qc("text2"))
            p.drawText(QRectF(x, y_meta, w - x - 14, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mfm.elidedText(" · ".join(bits) or "已完成一次生成", Qt.TextElideMode.ElideRight, int(w - x - 18)))
        else:
            p.setPen(qc("text2"))
            text = "还没有生成记录，去对话试试" if sp.get("online") else "服务启动并对话后会显示"
            p.drawText(QRectF(x, y_meta, w - x - 14, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mfm.elidedText(text, Qt.TextElideMode.ElideRight, int(w - x - 18)))

        # dashed separator
        y_sep = y_meta + 24
        pen = QPen(qc("border", c["border_a"]), 1.0)
        pen.setStyle(Qt.PenStyle.DashLine)
        p.setPen(pen)
        p.drawLine(QPointF(x, y_sep), QPointF(w - 14, y_sep))

        # sub row
        sub_font = theme.app_font(10)
        p.setFont(sub_font)
        sfm = QFontMetrics(sub_font)
        p.setPen(qc("text3"))
        bits = []
        if live:
            if last:
                bits.append(f"上次 {round(float(last.get('tok_s') or 0))}")
            if sp.get("avg"):
                bits.append(f"平均 {round(float(sp['avg']))}")
            if sp.get("best"):
                bits.append(f"最佳 {round(float(sp['best']))}")
            sub = " · ".join(bits) or "生成结束后会保留上次与平均速度"
        elif last:
            if sp.get("avg"):
                bits.append(f"平均 {round(float(sp['avg']))} tok/s")
            if sp.get("best"):
                bits.append(f"最佳 {round(float(sp['best']))}")
            if sp.get("count"):
                bits.append(f"共 {int(sp['count']):,} 次")
            sub = " · ".join(bits)
        else:
            sub = "生成时实时 · 结束后保留"
        p.drawText(QRectF(x, y_sep + 5, w - x - 14, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, sfm.elidedText(sub, Qt.TextElideMode.ElideRight, int(w - x - 18)))
        p.end()


def from_ago(sec):
    from api import fmt_ago
    return fmt_ago(sec)


# --------------------------------------------------------------------------- KPI card
class KpiCard(Card):
    def __init__(self, title, icon_name, tone="accent"):
        super().__init__("card", (16, 14, 16, 13), 6)
        self.setMinimumHeight(126)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        top = HBox(spacing=6)
        self.title = label(title, "muted")
        self.title.setStyleSheet("font-size:12px; font-weight:600;")
        self.tag = Tag("", "plain")
        self.tag.hide()
        top.addWidget(self.title)
        top.addWidget(self.tag)
        top.addStretch(1)
        ic_box = QLabel()
        ic_box.setFixedSize(28, 28)
        ic_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic_col = {"accent": theme.C["accent"], "ok": theme.C["ok"], "info": theme.C["info"], "violet": theme.C["violet"]}[tone]
        ic_bg = {"accent": rgba(theme.C["accent"], 0.13), "ok": rgba(theme.C["ok"], 0.12), "info": rgba(theme.C["info"], 0.12), "violet": rgba(theme.C["violet"], 0.13)}[tone]
        ic_box.setStyleSheet(f"background:{ic_bg}; border-radius:9px;")
        ic_box.setPixmap(icons.render_pixmap(icon_name, ic_col, size=15))
        top.addWidget(ic_box)
        self.body.addLayout(top)
        val_row = HBox(spacing=5)
        self.value = label("—", "kpiVal")
        self.value_small = label("", "kpiValSmall")
        val_row.addWidget(self.value)
        val_row.addWidget(self.value_small, 0, Qt.AlignmentFlag.AlignBottom)
        val_row.addStretch(1)
        self.body.addLayout(val_row)
        self.middle = None
        self.sub_row = HBox(spacing=6)
        self.sub_left = label("", "dim")
        self.sub_right = label("", "dim")
        self.sub_row.addWidget(self.sub_left)
        self.sub_row.addStretch(1)
        self.sub_row.addWidget(self.sub_right)
        self.sub_wrap = QWidget()
        self.sub_wrap.setLayout(self.sub_row)
        self.body.addStretch(1)
        self.body.addWidget(self.sub_wrap)

    def set_tag(self, text, tone="plain"):
        if text:
            self.tag.setText(text)
            self.tag.set_tone(tone)
            self.tag.show()
        else:
            self.tag.hide()


# --------------------------------------------------------------------------- toast
class Toast(QLabel):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        self.setMaximumWidth(420)
        self.hide()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)
        self._effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._effect)

    def show_message(self, text, tone="info", ms=3200):
        c = theme.C
        col = {"ok": c["ok"], "error": c["danger"], "warn": c["warn"], "info": c["info"]}.get(tone, c["info"])
        self.setStyleSheet(
            f"background:{c['panel3']}; color:{c['text']}; border:1px solid {rgba(col, 0.45)};"
            f"border-left:3px solid {col}; border-radius:10px; padding:10px 14px; font-size:12.5px;"
        )
        self.setText(text)
        self.adjustSize()
        self.reposition()
        self.show()
        self.raise_()
        self._timer.start(ms)

    def reposition(self):
        par = self.parentWidget()
        if par:
            self.move(par.width() - self.width() - 24, par.height() - self.height() - 22)
