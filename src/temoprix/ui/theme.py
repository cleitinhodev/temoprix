"""Dark (default, based on the original Calculadora de Horas palette) and light themes."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    name: str
    bg: str          # window
    panel: str       # cards
    panel2: str      # inputs
    deep: str        # sidebar / pressed
    border: str
    text: str
    muted: str
    accent: str
    accent_text: str
    hover: str
    danger: str
    success: str


DARK = Palette("dark", bg="#222222", panel="#2b2b2b", panel2="#333333", deep="#111111",
               border="#444444", text="#f2f2f2", muted="#a8a8a8", accent="#ffb43b",
               accent_text="#1a1a1a", hover="#3a3a3a", danger="#ff6b6b", success="#5fd38d")
LIGHT = Palette("light", bg="#f1f1f3", panel="#ffffff", panel2="#f7f7f9", deep="#e4e4e8",
                border="#d0d0d6", text="#1d1d1f", muted="#6b6b73", accent="#d98200",
                accent_text="#ffffff", hover="#ebebef", danger="#c62828", success="#1f8a4c")
THEMES = {"dark": DARK, "light": LIGHT}


def stylesheet(p: Palette, scale: float = 1.0) -> str:
    def px(v: float) -> str:
        return f"{max(1, round(v * scale))}px"

    return f"""
* {{ font-family: "Segoe UI", "Inter", "Noto Sans", "Helvetica Neue", Arial, sans-serif;
     font-size: {px(14)}; color: {p.text}; }}
QMainWindow, QWidget#Central, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget,
QWidget#Page {{ background: {p.bg}; }}
QToolTip {{ background: {p.deep}; color: {p.text}; border: 1px solid {p.border}; padding: 4px; }}

/* sidebar */
QFrame#SidebarFrame {{ background: {p.deep}; border-right: 1px solid {p.border}; }}
QLabel#Brand {{ font-size: {px(22)}; font-weight: 700; color: {p.text}; padding: 4px 0; }}
QLabel#BrandVersion {{ color: {p.muted}; font-size: {px(11)}; }}
QListWidget#Sidebar {{ background: transparent; border: none; outline: 0; }}
QListWidget#Sidebar::item {{ padding: {px(9)} {px(12)}; margin: 1px 6px; border-radius: 8px;
                             color: {p.muted}; }}
QListWidget#Sidebar::item:hover {{ background: {p.hover}; color: {p.text}; }}
QListWidget#Sidebar::item:selected {{ background: {p.panel2}; color: {p.text};
                                      border-left: 3px solid {p.accent}; }}
QLabel#Credit {{ color: {p.muted}; font-size: {px(11)}; }}
QLabel#Credit a {{ color: {p.accent}; }}

/* page header */
QLabel#PageTitle {{ font-size: {px(26)}; font-weight: 700; }}
QLabel#PageSubtitle {{ color: {p.muted}; font-size: {px(13)}; }}
QLabel#SectionTitle {{ font-size: {px(15)}; font-weight: 600; color: {p.accent}; }}
QLabel#Muted, QLabel#Hint {{ color: {p.muted}; }}
QLabel#Hint {{ font-size: {px(12)}; }}
QLabel#Error {{ color: {p.danger}; font-weight: 600; }}
QLabel#Ok {{ color: {p.success}; }}

/* cards */
QFrame#Card {{ background: {p.panel}; border: 1px solid {p.border}; border-radius: 14px; }}
QFrame#ResultCard {{ background: {p.deep}; border: 1px solid {p.border}; border-radius: 14px; }}
QLabel#ResultBig {{ font-size: {px(44)}; font-weight: 700; font-family: "Cascadia Mono",
                    "Consolas", "JetBrains Mono", "DejaVu Sans Mono", monospace; }}
QLabel#ResultText {{ font-size: {px(32)}; font-weight: 700; }}
QLabel#ResultMid {{ font-size: {px(20)}; font-weight: 600; }}
QLabel#ResultLabel {{ color: {p.muted}; font-size: {px(12)}; text-transform: uppercase; }}
QLabel#Mono {{ font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono", monospace; }}

/* inputs */
QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit, QTimeEdit, QComboBox,
QPlainTextEdit, QTextEdit {{
    background: {p.panel2}; border: 1px solid {p.border}; border-radius: 8px;
    padding: {px(6)} {px(9)}; selection-background-color: {p.accent};
    selection-color: {p.accent_text}; }}
QLineEdit:focus, QSpinBox:focus, QDateEdit:focus, QDateTimeEdit:focus, QComboBox:focus,
QTimeEdit:focus, QPlainTextEdit:focus, QDoubleSpinBox:focus {{ border: 1px solid {p.accent}; }}
QLineEdit#BigInput {{ font-size: {px(22)}; padding: {px(8)} {px(12)};
                      font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono", monospace; }}
QLineEdit#UnitField {{ font-size: {px(20)}; qproperty-alignment: AlignCenter;
                       font-family: "Cascadia Mono", "Consolas", "DejaVu Sans Mono", monospace; }}
QLineEdit[invalid="true"] {{ border: 1px solid {p.danger}; }}
QComboBox::drop-down {{ border: none; width: {px(22)}; }}
QComboBox QAbstractItemView {{ background: {p.panel}; border: 1px solid {p.border};
                               selection-background-color: {p.accent};
                               selection-color: {p.accent_text}; }}
QCheckBox, QRadioButton {{ spacing: 8px; }}
QCheckBox::indicator, QRadioButton::indicator {{ width: {px(16)}; height: {px(16)}; }}

/* buttons */
QPushButton, QToolButton {{ background: {p.panel2}; border: 1px solid {p.border};
    border-radius: 8px; padding: {px(7)} {px(14)}; }}
QPushButton:hover, QToolButton:hover {{ background: {p.hover}; }}
QPushButton:pressed, QToolButton:pressed {{ background: {p.deep}; }}
QPushButton:disabled {{ color: {p.muted}; }}
QPushButton#Primary {{ background: {p.accent}; color: {p.accent_text}; border: none;
                       font-weight: 700; padding: {px(9)} {px(22)}; font-size: {px(15)}; }}
QPushButton#Primary:hover {{ background: {p.accent}; border: 2px solid {p.text}; }}
QPushButton#Ghost, QToolButton#Ghost {{ background: transparent; border: 1px solid transparent; }}
QPushButton#Ghost:hover, QToolButton#Ghost:hover {{ background: {p.hover};
                                                    border: 1px solid {p.border}; }}
QPushButton#OpButton {{ font-size: {px(30)}; font-weight: 700; min-width: {px(54)};
    min-height: {px(46)}; padding: 0; border-radius: 10px; background: {p.panel2};
    border: 2px solid {p.border}; }}
QPushButton#OpButton:checked {{ border: 2px solid {p.text}; background: {p.deep}; }}
QPushButton#BigOp {{ font-size: {px(40)}; font-weight: 700; min-width: {px(90)};
    min-height: {px(70)}; border-radius: 12px; border: 2px solid {p.border};
    background: {p.bg}; }}
QPushButton#BigOp:checked {{ border: 2px solid {p.text}; background: {p.deep}; }}
QPushButton#Danger {{ color: {p.danger}; }}

/* tables & lists */
QTableWidget, QTableView, QListWidget, QTreeWidget {{ background: {p.panel};
    border: 1px solid {p.border}; border-radius: 10px; gridline-color: {p.border};
    alternate-background-color: {p.panel2}; selection-background-color: {p.accent};
    selection-color: {p.accent_text}; }}
QHeaderView::section {{ background: {p.deep}; color: {p.muted}; border: none;
    border-bottom: 1px solid {p.border}; padding: {px(6)}; font-weight: 600; }}
QTableCornerButton::section {{ background: {p.deep}; border: none; }}

/* tabs */
QTabWidget::pane {{ border: none; }}
QTabBar::tab {{ background: transparent; color: {p.muted}; padding: {px(8)} {px(16)};
    border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {p.text}; border-bottom: 2px solid {p.accent}; }}
QTabBar::tab:hover {{ color: {p.text}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {p.border}; border-radius: 4px; min-height: 30px; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {p.border}; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QStatusBar {{ background: {p.deep}; color: {p.muted}; }}
QMenu {{ background: {p.panel}; border: 1px solid {p.border}; }}
QMenu::item:selected {{ background: {p.accent}; color: {p.accent_text}; }}
QCalendarWidget QWidget {{ alternate-background-color: {p.panel2}; }}
QCalendarWidget QToolButton {{ color: {p.text}; background: transparent; border: none; }}
QCalendarWidget QAbstractItemView:enabled {{ background: {p.panel}; color: {p.text};
    selection-background-color: {p.accent}; selection-color: {p.accent_text}; }}
"""
