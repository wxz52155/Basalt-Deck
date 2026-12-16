"""Theme palette + Qt stylesheet for the native desktop app (obsidian & ember, dark/light)."""
from pathlib import Path
import sys

from PySide6.QtGui import QColor, QFont


def _find_assets() -> Path:
    cands = []
    if getattr(sys, "_MEIPASS", ""):
        cands += [Path(sys._MEIPASS) / "desktop" / "assets", Path(sys._MEIPASS) / "assets"]
    cands.append(Path(__file__).resolve().parent / "assets")
    for c in cands:
        if c.exists():
            return c
    return cands[-1]


ASSETS = _find_assets()

DARK = {
    "name": "dark",
    "bg": "#090b0e",
    "bg2": "#0c0f13",
    "sidebar": "#0c0f13",
    "topbar": "#0a0d11",
    "panel": "#12161b",
    "panel2": "#171c22",
    "panel3": "#1d232b",
    "border": "#ffffff",
    "border_a": 0.07,
    "border_strong": "#ffffff",
    "border_strong_a": 0.13,
    "text": "#f3f5f8",
    "text2": "#a6b0bd",
    "text3": "#6f7a89",
    "accent": "#ff7a2f",
    "accent2": "#ffb224",
    "accent_strong": "#ff5a1f",
    "accent_soft": "#ff7a2f",
    "accent_soft_a": 0.13,
    "accent_line": "#ff7a2f",
    "accent_line_a": 0.32,
    "ok": "#38d39f",
    "ok_text": "#38d39f",
    "ok_soft": "#38d39f",
    "ok_soft_a": 0.12,
    "warn": "#ffc247",
    "warn_soft": "#ffc247",
    "warn_soft_a": 0.12,
    "danger": "#ff6272",
    "danger_text": "#ff8f9b",
    "danger_soft": "#ff6272",
    "danger_soft_a": 0.12,
    "info": "#5aa9ff",
    "info_soft": "#5aa9ff",
    "info_soft_a": 0.12,
    "violet": "#a78bfa",
    "violet_soft": "#a78bfa",
    "violet_soft_a": 0.13,
    "hover": "#ffffff",
    "hover_a": 0.045,
    "input_bg": "#0f1318",
    "terminal_bg": "#07090c",
    "scroll_thumb": "#808a98",
    "scroll_thumb_a": 0.32,
    "hero_glow": "#ff7a2f",
    "hero_glow_a": 0.16,
    "orb_bg1": "#1d4a3c",
    "orb_bg2": "#10231d",
    "orb_fg": "#7af0c6",
    "orb_border": "#38d39f",
    "orb_border_a": 0.35,
    "orb_idle1": "#2c333d",
    "orb_idle2": "#14181e",
    "chart_grad": "#ff8a3d",
}

LIGHT = {
    "name": "light",
    "bg": "#f3f1ec",
    "bg2": "#efece6",
    "sidebar": "#ffffff",
    "topbar": "#f3f1ec",
    "panel": "#ffffff",
    "panel2": "#f8f6f2",
    "panel3": "#f1eee8",
    "border": "#171721",
    "border_a": 0.08,
    "border_strong": "#171721",
    "border_strong_a": 0.16,
    "text": "#1a1c21",
    "text2": "#5b6470",
    "text3": "#8b929c",
    "accent": "#ff7a2f",
    "accent2": "#ffb224",
    "accent_strong": "#ff5a1f",
    "accent_soft": "#ff7a2f",
    "accent_soft_a": 0.14,
    "accent_line": "#ff7a2f",
    "accent_line_a": 0.34,
    "ok": "#38d39f",
    "ok_text": "#0e9a72",
    "ok_soft": "#38d39f",
    "ok_soft_a": 0.14,
    "warn": "#d99a1c",
    "warn_soft": "#ffc247",
    "warn_soft_a": 0.18,
    "danger": "#d9485a",
    "danger_text": "#c03546",
    "danger_soft": "#ff6272",
    "danger_soft_a": 0.12,
    "info": "#2f7fd8",
    "info_soft": "#5aa9ff",
    "info_soft_a": 0.14,
    "violet": "#7c5cf0",
    "violet_soft": "#a78bfa",
    "violet_soft_a": 0.16,
    "hover": "#14141e",
    "hover_a": 0.045,
    "input_bg": "#fbfaf8",
    "terminal_bg": "#14171c",
    "scroll_thumb": "#8b929c",
    "scroll_thumb_a": 0.4,
    "hero_glow": "#ff7a2f",
    "hero_glow_a": 0.13,
    "orb_bg1": "#1d4a3c",
    "orb_bg2": "#10231d",
    "orb_fg": "#7af0c6",
    "orb_border": "#38d39f",
    "orb_border_a": 0.35,
    "orb_idle1": "#2c333d",
    "orb_idle2": "#14181e",
    "chart_grad": "#ff8a3d",
}

C = dict(DARK)
_THEME = "dark"


def set_theme(name):
    global C, _THEME
    _THEME = "light" if name == "light" else "dark"
    C = dict(LIGHT if _THEME == "light" else DARK)
    return _THEME


def theme_name():
    return _THEME


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgba(hex_color, alpha):
    r, g, b = hex_to_rgb(hex_color)
    return f"rgba({r}, {g}, {b}, {alpha})"


def qc(key, alpha=None):
    """QColor from palette key (optionally overriding alpha)."""
    if key in C and isinstance(C[key], str) and C[key].startswith("#"):
        col = QColor(C[key])
    else:
        col = QColor(key)
    if alpha is not None:
        col.setAlphaF(alpha)
    return col


def app_font(size=13, weight=400, display=False):
    f = QFont()
    if display:
        f.setFamilies(["Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI", "PingFang SC"])
    else:
        f.setFamilies(["Segoe UI Variable Text", "Segoe UI", "Microsoft YaHei UI", "PingFang SC"])
    f.setPixelSize(size)
    f.setWeight(QFont.Weight(weight) if weight in (400, 500, 600, 700, 800) else QFont.Weight.Normal)
    return f


def build_qss():
    c = C
    border = rgba(c["border"], c["border_a"])
    border_strong = rgba(c["border_strong"], c["border_strong_a"])
    accent_soft = rgba(c["accent_soft"], c["accent_soft_a"])
    accent_line = rgba(c["accent_line"], c["accent_line_a"])
    ok_soft = rgba(c["ok_soft"], c["ok_soft_a"])
    warn_soft = rgba(c["warn_soft"], c["warn_soft_a"])
    danger_soft = rgba(c["danger_soft"], c["danger_soft_a"])
    info_soft = rgba(c["info_soft"], c["info_soft_a"])
    violet_soft = rgba(c["violet_soft"], c["violet_soft_a"])
    hover = rgba(c["hover"], c["hover_a"])
    thumb = rgba(c["scroll_thumb"], c["scroll_thumb_a"])
    check_url = (ASSETS / "check.png").as_posix()
    return f"""
* {{
    font-family: "Segoe UI Variable Text", "Segoe UI", "Microsoft YaHei UI", "PingFang SC";
    font-size: 13px;
    color: {c['text']};
    outline: 0;
}}
QMainWindow, QWidget#root {{ background: {c['bg']}; }}
QWidget#pageBody, QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: 0; }}
QToolTip {{ background: {c['panel3']}; color: {c['text']}; border: 1px solid {border_strong}; padding: 5px 8px; border-radius: 6px; }}
QMenu {{
    background: {c['panel']}; color: {c['text']}; border: 1px solid {border_strong};
    border-radius: 8px; padding: 6px;
}}
QMenu::item {{
    background: transparent; color: {c['text']}; padding: 7px 22px 7px 14px;
    border-radius: 6px; margin: 1px 2px;
}}
QMenu::item:selected {{ background: {accent_soft}; color: {c['accent']}; }}
QMenu::item:disabled {{ color: {c['text3']}; background: transparent; }}
QMenu::separator {{ height: 1px; background: {border}; margin: 5px 8px; }}
QMenu::icon {{ padding-left: 8px; }}

/* ---------------- sidebar ---------------- */
QFrame#sidebar {{ background: {c['sidebar']}; border-right: 1px solid {border}; }}
QLabel#brandName {{ font-family: "Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI"; font-size: 17px; font-weight: 700; }}
QLabel#brandSub {{ color: {c['text3']}; font-size: 10px; }}
QLabel#navLabel {{ color: {c['text3']}; font-size: 10px; font-weight: 700; padding: 12px 10px 4px 10px; }}
QPushButton#navBtn {{
    text-align: left; padding: 9px 12px; border-radius: 11px; border: 0;
    background: transparent; color: {c['text2']}; font-weight: 600; font-size: 13px;
}}
QPushButton#navBtn:hover {{ background: {hover}; color: {c['text']}; }}
QPushButton#navBtn:checked {{ background: {accent_soft}; color: {c['accent']}; }}
QFrame#sideEngine {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 13px; }}
QPushButton#sideQuit {{
    text-align: left; padding: 9px 12px; border-radius: 10px; border: 0;
    background: transparent; color: {c['text3']}; font-weight: 600;
}}
QPushButton#sideQuit:hover {{ background: {danger_soft}; color: {c['danger_text']}; }}

/* ---------------- top bar ---------------- */
QFrame#topbar {{ background: {c['topbar']}; border-bottom: 1px solid {border}; }}
QLabel#pageTitle {{ font-family: "Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI"; font-size: 21px; font-weight: 700; }}
QLabel#pageSub {{ color: {c['text2']}; font-size: 12px; }}
QFrame#hwPill {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 10px; }}
QLabel#hwPillText {{ color: {c['text2']}; font-size: 11px; font-weight: 600; }}
QFrame#servicePill {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 10px; }}
QLabel#servicePillText {{ font-size: 12px; font-weight: 600; color: {c['text2']}; }}

/* ---------------- cards & text ---------------- */
QFrame#card {{ background: {c['panel']}; border: 1px solid {border}; border-radius: 16px; }}
QFrame#cardSoft {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 14px; }}
QFrame#heroCard {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {c['panel']}, stop:1 {c['panel2']}); border: 1px solid {border}; border-radius: 18px; }}
QFrame#innerBox {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 12px; }}
QLabel#eyebrow {{ color: {c['accent']}; font-size: 10px; font-weight: 700; }}
QLabel#heroTitle {{ font-family: "Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI"; font-size: 27px; font-weight: 700; }}
QLabel#heroDesc {{ color: {c['text2']}; font-size: 13px; }}
QLabel#cardTitle {{ font-family: "Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI"; font-size: 15px; font-weight: 700; }}
QLabel#cardSub {{ color: {c['text3']}; font-size: 11px; }}
QLabel#muted {{ color: {c['text2']}; font-size: 12px; }}
QLabel#dim {{ color: {c['text3']}; font-size: 11px; }}
QLabel#kpiVal {{ font-family: "Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI"; font-size: 23px; font-weight: 700; }}
QLabel#kpiValSmall {{ color: {c['text3']}; font-size: 12px; }}
QLabel#factKey {{ color: {c['text3']}; font-size: 11px; }}
QLabel#factVal {{ font-size: 12px; font-weight: 600; }}
QLabel#code {{ font-family: "Cascadia Code", "Consolas", "Microsoft YaHei UI"; font-size: 12px; }}
QLabel#mono {{ font-family: "Cascadia Code", "Consolas", monospace; font-size: 11px; color: {c['text2']}; }}

/* ---------------- buttons ---------------- */
QPushButton#primary {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ff9a4d, stop:0.55 #ff6a24, stop:1 #ff4d1a);
    color: #ffffff; border: 0; border-radius: 11px; padding: 9px 16px; font-weight: 700;
}}
QPushButton#primary:hover {{ background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ffab66, stop:0.55 #ff7a3a, stop:1 #ff5a28); }}
QPushButton#primary:disabled {{ background: {c['panel3']}; color: {c['text3']}; }}
QPushButton#danger {{
    background: {danger_soft}; color: {c['danger_text']}; border: 1px solid {rgba(c['danger'], 0.38)};
    border-radius: 11px; padding: 9px 16px; font-weight: 700;
}}
QPushButton#danger:hover {{ background: {rgba(c['danger'], 0.2)}; }}
QPushButton#outline {{
    background: {c['panel2']}; color: {c['text']}; border: 1px solid {border_strong};
    border-radius: 11px; padding: 9px 16px; font-weight: 600;
}}
QPushButton#outline:hover {{ background: {c['panel3']}; }}
QPushButton#outline:disabled {{ color: {c['text3']}; }}
QPushButton#ghost {{
    background: transparent; color: {c['text2']}; border: 0; border-radius: 9px; padding: 6px 10px; font-weight: 600; font-size: 12px;
}}
QPushButton#ghost:hover {{ background: {hover}; color: {c['text']}; }}
QPushButton#iconBtn {{
    background: transparent; border: 1px solid {border}; border-radius: 10px; padding: 7px;
}}
QPushButton#iconBtn:hover {{ background: {c['panel2']}; border-color: {border_strong}; }}
QPushButton#miniCopy {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 7px; padding: 4px; }}
QPushButton#miniCopy:hover {{ border-color: {accent_line}; }}
QPushButton#pillBtn {{
    background: {c['panel2']}; border: 1px solid {border}; border-radius: 9px;
    padding: 6px 10px; color: {c['text2']}; font-size: 12px; font-weight: 600;
}}
QPushButton#pillBtn:hover {{ border-color: {border_strong}; color: {c['text']}; }}
QPushButton#pillBtn:checked {{ background: {accent_soft}; border-color: {accent_line}; color: {c['accent']}; }}
QPushButton#segBtn {{
    background: transparent; border: 0; border-radius: 8px; padding: 5px 11px; color: {c['text2']}; font-size: 11.5px; font-weight: 600;
}}
QPushButton#segBtn:checked {{ background: {c['panel3']}; color: {c['text']}; }}
QFrame#segBox {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 10px; }}

/* ---------------- inputs ---------------- */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {c['input_bg']}; border: 1px solid {border}; border-radius: 9px;
    padding: 7px 10px; color: {c['text']}; selection-background-color: {c['accent']}; selection-color: #fff;
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border-color: {accent_line}; }}
QComboBox::drop-down {{ border: 0; width: 24px; }}
QComboBox QAbstractItemView {{
    background: {c['panel2']}; color: {c['text']}; border: 1px solid {border_strong}; border-radius: 8px;
    selection-background-color: {accent_soft}; selection-color: {c['accent']}; outline: 0; padding: 4px;
}}
QComboBox QAbstractItemView::item {{ color: {c['text']}; padding: 6px 8px; min-height: 22px; }}
QComboBox QAbstractItemView::item:selected {{ background: {accent_soft}; color: {c['accent']}; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 16px; border: 0; background: transparent; }}
QPlainTextEdit, QTextEdit, QTextBrowser {{
    background: {c['input_bg']}; border: 1px solid {border}; border-radius: 11px; padding: 8px;
    color: {c['text']}; selection-background-color: {c['accent']}; selection-color: #fff;
}}
QPlainTextEdit:focus, QTextEdit:focus {{ border-color: {accent_line}; }}
QSlider::groove:horizontal {{ height: 5px; background: {c['panel3']}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {c['accent']}; border-radius: 3px; }}
QSlider::add-page:horizontal {{ background: {c['panel3']}; border-radius: 3px; }}
QSlider::handle:horizontal {{ width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; background: #ffffff; border: 2px solid {c['accent']}; }}
QCheckBox {{ color: {c['text2']}; spacing: 7px; font-size: 12px; }}
QCheckBox::indicator {{ width: 15px; height: 15px; border-radius: 4px; border: 1px solid {border_strong}; background: {c['input_bg']}; }}
QCheckBox::indicator:checked {{ background: {c['accent']}; border-color: {c['accent']}; image: url("{check_url}"); }}
QRadioButton {{ color: {c['text2']}; spacing: 7px; }}

/* ---------------- lists / scroll ---------------- */
QListWidget {{ background: transparent; border: 0; outline: 0; }}
QListWidget::item {{ border-radius: 10px; padding: 7px 9px; color: {c['text2']}; }}
QListWidget::item:hover {{ background: {hover}; }}
QListWidget::item:selected {{ background: {accent_soft}; color: {c['text']}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {thumb}; border-radius: 4px; min-height: 32px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {thumb}; border-radius: 4px; min-width: 32px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ---------------- tags / pills ---------------- */
QLabel#tagOk {{ background: {ok_soft}; color: {c['ok_text']}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700; }}
QLabel#tagWarn {{ background: {warn_soft}; color: {c['warn']}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700; }}
QLabel#tagAccent {{ background: {accent_soft}; color: {c['accent']}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700; }}
QLabel#tagDanger {{ background: {danger_soft}; color: {c['danger_text']}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700; }}
QLabel#tagInfo {{ background: {info_soft}; color: {c['info']}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700; }}
QLabel#tagViolet {{ background: {violet_soft}; color: {c['violet']}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 700; }}
QLabel#tagPlain {{ background: {c['panel2']}; color: {c['text2']}; border: 1px solid {border}; border-radius: 9px; padding: 2px 7px; font-size: 10px; font-weight: 600; }}

QFrame#noticeWarn {{ background: {warn_soft}; border: 1px solid {rgba(c['warn'], 0.28)}; border-radius: 12px; }}
QFrame#noticeOk {{ background: {ok_soft}; border: 1px solid {rgba(c['ok'], 0.28)}; border-radius: 12px; }}
QFrame#noticeDanger {{ background: {danger_soft}; border: 1px solid {rgba(c['danger'], 0.3)}; border-radius: 12px; }}
QFrame#noticeInfo {{ background: {info_soft}; border: 1px solid {rgba(c['info'], 0.28)}; border-radius: 12px; }}

QFrame#chatSide {{ background: {c['panel2']}; border: 0; border-right: 1px solid {border}; border-top-left-radius: 16px; border-bottom-left-radius: 16px; }}
QFrame#chatHead {{ background: transparent; border: 0; border-bottom: 1px solid {border}; }}
QFrame#composer {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 14px; }}
QFrame#chatBubbleUser {{ background: {accent_soft}; border: 1px solid {accent_line}; border-radius: 14px; }}
QFrame#chatBubbleBot {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 14px; }}
QFrame#logToolbar {{ background: {c['panel2']}; border: 1px solid {border}; border-radius: 12px; }}
QLabel#logView {{ background: {c['terminal_bg']}; color: #d6dde8; border: 1px solid {border}; border-radius: 12px; padding: 10px; font-family: "Cascadia Code", "Consolas", monospace; font-size: 11.5px; }}
"""
