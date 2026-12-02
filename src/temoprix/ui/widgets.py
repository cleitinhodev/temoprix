"""Reusable widgets: page skeleton, cards, result card, copy buttons, value tables."""

from __future__ import annotations

from typing import Callable, Iterable

from PySide6.QtCore import QDate, QDateTime, Qt, QTime, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QAbstractItemView, QDateEdit, QDateTimeEdit, QFrame, QGridLayout,
                               QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QSizePolicy, QTableWidget, QTableWidgetItem,
                               QToolButton, QVBoxLayout, QWidget)

from .i18n import language, tr


def copy_to_clipboard(text: str, ctx=None) -> None:
    QGuiApplication.clipboard().setText(text)
    if ctx is not None:
        ctx.toast.emit(tr("Copiado: {t}").format(t=text if len(text) < 60 else text[:57] + "…"))


def label(text: str = "", name: str | None = None, wrap: bool = False,
          selectable: bool = False) -> QLabel:
    lab = QLabel(text)
    if name:
        lab.setObjectName(name)
    lab.setWordWrap(wrap)
    if selectable:
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return lab


def button(text: str, slot: Callable | None = None, name: str | None = None,
           tip: str | None = None) -> QPushButton:
    b = QPushButton(text)
    if name:
        b.setObjectName(name)
    if slot:
        b.clicked.connect(lambda _checked=False: slot())
    if tip:
        b.setToolTip(tip)
    b.setCursor(Qt.PointingHandCursor)
    return b


def hbox(*items, spacing: int = 8, stretch_end: bool = False, margins=(0, 0, 0, 0)) -> QHBoxLayout:
    lay = QHBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    for it in items:
        if it is None:
            lay.addStretch(1)
        elif isinstance(it, int):
            lay.addSpacing(it)
        elif isinstance(it, QWidget):
            lay.addWidget(it)
        else:
            lay.addLayout(it)
    if stretch_end:
        lay.addStretch(1)
    return lay


class Card(QFrame):
    def __init__(self, title: str | None = None, name: str = "Card", parent=None):
        super().__init__(parent)
        self.setObjectName(name)
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(18, 16, 18, 16)
        self.lay.setSpacing(10)
        if title:
            self.lay.addWidget(label(title, "SectionTitle"))

    def add(self, item, stretch: int = 0):
        if isinstance(item, QWidget):
            self.lay.addWidget(item, stretch)
        else:
            self.lay.addLayout(item, stretch)
        return item


class CopyButton(QToolButton):
    def __init__(self, getter: Callable[[], str], ctx=None, text: str | None = None):
        super().__init__()
        self.setObjectName("Ghost")
        self.setText(text or tr("Copiar"))
        self.setToolTip(tr("Copiar para a área de transferência"))
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(lambda: copy_to_clipboard(getter(), ctx) if getter() else None)


class ResultCard(QFrame):
    """Big result (old app style) + caption + secondary lines + copy button."""

    def __init__(self, ctx, caption: str = "", parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.setObjectName("ResultCard")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(4)
        top = QHBoxLayout()
        self.caption = label(caption, "ResultLabel")
        top.addWidget(self.caption)
        top.addStretch(1)
        self.copy_btn = CopyButton(self.text, ctx)
        top.addWidget(self.copy_btn)
        lay.addLayout(top)
        self.big = label("—", "ResultBig", selectable=True)
        self.big.setWordWrap(True)
        lay.addWidget(self.big)
        self.sub = label("", "ResultMid", wrap=True, selectable=True)
        lay.addWidget(self.sub)
        self.extra = label("", "Muted", wrap=True, selectable=True)
        lay.addWidget(self.extra)
        self.sub.hide()
        self.extra.hide()

    def text(self) -> str:
        t = self.big.text()
        return "" if t in ("—", "") or self.big.objectName() == "Error" else t

    def set_result(self, main: str, sub: str = "", extra: str = "", caption: str | None = None):
        # long textual answers ("31 anos, 3 meses…") read better in a proportional font
        wordy = sum(c.isalpha() for c in main) > 3
        self.big.setObjectName("ResultText" if wordy else "ResultBig")
        self.big.style().unpolish(self.big)
        self.big.style().polish(self.big)
        self.big.setText(main)
        if caption is not None:
            self.caption.setText(caption)
        self.sub.setText(sub)
        self.sub.setVisible(bool(sub))
        self.extra.setText(extra)
        self.extra.setVisible(bool(extra))

    def set_error(self, message: str):
        self.big.setObjectName("Error")
        self.big.style().unpolish(self.big)
        self.big.style().polish(self.big)
        self.big.setText(message)
        self.sub.hide()
        self.extra.hide()

    def reset(self):
        self.set_result("—")


class ValueTable(QTableWidget):
    """Two/three column read-only table; double-click copies the value."""

    def __init__(self, ctx, headers: Iterable[str] = (), parent=None):
        headers = list(headers) or [tr("Item"), tr("Valor")]
        super().__init__(0, len(headers), parent)
        self.ctx = ctx
        self.setHorizontalHeaderLabels(headers)
        self.verticalHeader().hide()
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        hh = self.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        self.setToolTip(tr("Clique duas vezes numa linha para copiar o valor"))
        self.cellDoubleClicked.connect(self._copy_row)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(160)

    def _copy_row(self, row: int, _col: int):
        item = self.item(row, 1)
        if item:
            copy_to_clipboard(item.text(), self.ctx)

    def set_rows(self, rows: Iterable[Iterable[str]]):
        rows = [list(r) for r in rows]
        self.setRowCount(len(rows))
        for r, values in enumerate(rows):
            for c, v in enumerate(values):
                it = QTableWidgetItem(str(v))
                if c == 1:
                    it.setData(Qt.UserRole, str(v))
                self.setItem(r, c, it)
        self.resizeRowsToContents()

    def as_text(self) -> str:
        lines = []
        for r in range(self.rowCount()):
            cells = [self.item(r, c).text() if self.item(r, c) else ""
                     for c in range(self.columnCount())]
            lines.append("\t".join(cells))
        return "\n".join(lines)


class Page(QWidget):
    """Base class of every tool page. Override ``calculate`` / ``clear``."""

    title = ""
    subtitle = ""
    icon = "•"

    def __init__(self, ctx, parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.setObjectName("Page")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        outer.addWidget(scroll)
        inner = QWidget()
        inner.setObjectName("Page")
        scroll.setWidget(inner)
        self.body = QVBoxLayout(inner)
        self.body.setContentsMargins(28, 22, 28, 22)
        self.body.setSpacing(14)
        self.body.addWidget(label(tr(self.title), "PageTitle"))
        if self.subtitle:
            self.body.addWidget(label(tr(self.subtitle), "PageSubtitle", wrap=True))
        self.build()
        self.body.addStretch(1)

    # hooks -----------------------------------------------------------------
    def build(self):
        raise NotImplementedError

    def calculate(self):
        pass

    def on_enter(self):
        self.calculate()

    def clear(self):
        pass

    def main_result(self) -> str:
        return ""

    def add(self, item, stretch: int = 0):
        if isinstance(item, QWidget):
            self.body.addWidget(item, stretch)
        else:
            self.body.addLayout(item, stretch)
        return item

    def record(self, expression: str, result: str):
        self.ctx.add_history(tr(self.title), expression, result)


class DurationEdit(QLineEdit):
    """Free-text duration input with live validation (red border when invalid)."""

    submitted = Signal()

    def __init__(self, ctx, placeholder: str = "", default_unit: str = "h", parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.default_unit = default_unit
        self.setObjectName("BigInput")
        self.setPlaceholderText(placeholder or tr("ex.: 1:30, 1h30m, 90 min, 2d 3h"))
        self.textChanged.connect(self._validate)
        self.returnPressed.connect(self.submitted.emit)
        self.setClearButtonEnabled(True)

    def value(self):
        from ..core.parsing import parse_duration
        return parse_duration(self.text(), self.default_unit, self.ctx.year_mode)

    def _validate(self):
        from ..core.parsing import ParseError
        text = self.text().strip()
        ok = True
        tip = ""
        if text:
            try:
                d = self.value()
                tip = self.ctx.clock(d) + "  ·  " + self.ctx.compact(d)
            except (ParseError, ValueError, ZeroDivisionError) as exc:
                from .i18n import error_text
                ok = False
                tip = error_text(exc)
        self.setProperty("invalid", not ok)
        self.style().unpolish(self)
        self.style().polish(self)
        self.setToolTip(tip)


def date_edit(with_time: bool = False) -> QDateEdit | QDateTimeEdit:
    fmt_date = "dd/MM/yyyy" if language() == "pt" else "yyyy-MM-dd"
    if with_time:
        w = QDateTimeEdit(QDateTime.currentDateTime().addSecs(-QTime.currentTime().second()))
        w.setDisplayFormat(fmt_date + " HH:mm:ss")
    else:
        w = QDateEdit(QDate.currentDate())
        w.setDisplayFormat(fmt_date)
    w.setCalendarPopup(True)
    w.setMinimumDate(QDate(1, 1, 1))
    w.setMaximumDate(QDate(9999, 12, 31))
    return w


def grid(rows: list[list], spacing: int = 8) -> QGridLayout:
    g = QGridLayout()
    g.setHorizontalSpacing(spacing + 4)
    g.setVerticalSpacing(spacing)
    for r, row in enumerate(rows):
        for c, w in enumerate(row):
            if w is None:
                continue
            if isinstance(w, str):
                w = label(w)
            if isinstance(w, QWidget):
                g.addWidget(w, r, c)
            else:
                g.addLayout(w, r, c)
    return g
