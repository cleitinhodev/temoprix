"""Clock-time calculator: interval between times (midnight wrap) and time ± duration."""

from __future__ import annotations

from PySide6.QtWidgets import QButtonGroup, QCheckBox, QLineEdit

from ...core.clock import format_time_of_day, interval, parse_time_of_day, shift
from ...core.parsing import ParseError
from ..i18n import error_text, tr
from ..widgets import Card, DurationEdit, Page, ResultCard, button, grid, hbox, label


def time_edit(text: str) -> QLineEdit:
    e = QLineEdit(text)
    e.setObjectName("BigInput")
    e.setPlaceholderText("08:30")
    e.setMaximumWidth(220)
    return e


class ClockPage(Page):
    title = "Horários do relógio"
    subtitle = ("Quanto tempo vai de um horário a outro (virando a meia-noite: 23:00 → 01:00 = "
                "2 h) e que horas serão depois de somar ou subtrair um tempo.")
    icon = "◷"

    def build(self):
        c1 = Card(tr("Intervalo entre dois horários"))
        self.start = time_edit("22:00")
        self.end = time_edit("06:30")
        self.wrap = QCheckBox(tr("Virar a meia-noite quando o fim for menor que o início"))
        self.wrap.setChecked(True)
        c1.add(grid([[tr("Início"), self.start, tr("Fim"), self.end, None]]))
        c1.add(self.wrap)
        self.r1 = ResultCard(self.ctx, tr("Duração"))
        c1.add(self.r1)
        self.add(c1)

        c2 = Card(tr("Horário ± tempo"))
        self.base = time_edit("23:15")
        self.plus = button("+", name="OpButton")
        self.minus = button("−", name="OpButton")
        grp = QButtonGroup(self)
        for b in (self.plus, self.minus):
            b.setCheckable(True)
            grp.addButton(b)
        self.plus.setChecked(True)
        self.delta = DurationEdit(self.ctx)
        self.delta.setText("3h 50min")
        c2.add(hbox(label(tr("Horário")), self.base, self.plus, self.minus, self.delta))
        self.r2 = ResultCard(self.ctx, tr("Novo horário"))
        c2.add(self.r2)
        self.add(c2)
        c2.add(label(tr("Formatos aceitos: 08:30, 8h30, 0830, 8:30:15, 8:30 pm."), "Hint"))

        for w in (self.start, self.end, self.base):
            w.textChanged.connect(lambda _t: self._compute(False))
            w.returnPressed.connect(lambda: self.calculate())
        self.delta.textChanged.connect(lambda _t: self._compute(False))
        self.wrap.toggled.connect(lambda _c: self._compute(False))
        self.plus.toggled.connect(lambda _c: self._compute(False))
        self._compute(False)

    def calculate(self):
        self._compute(True)

    def _compute(self, record: bool):
        twelve = self.ctx.get("twelve_hour")
        try:
            s, e = parse_time_of_day(self.start.text()), parse_time_of_day(self.end.text())
            d = interval(s, e, self.wrap.isChecked())
            crosses = e < s and self.wrap.isChecked()
            self.r1.set_result(self.ctx.clock(d), self.ctx.verbose(d, ("h", "min", "s")),
                               (tr("Atravessa a meia-noite. ") if crosses else "") +
                               tr("{h} horas decimais").format(h=self.ctx.num(d.total("h"))))
            if record:
                self.record(f"{self.start.text()} → {self.end.text()}", self.ctx.clock(d))
        except (ParseError, ValueError) as exc:
            self.r1.set_error(error_text(exc))
        try:
            base = parse_time_of_day(self.base.text())
            delta = self.delta.value()
            if self.minus.isChecked():
                delta = -delta
            t, days = shift(base, delta)
            main = format_time_of_day(t, with_seconds=bool(t % 60), twelve_hour=twelve)
            if days:
                sign = "+" if days > 0 else "−"
                word = tr("dia") if abs(days) == 1 else tr("dias")
                tag = f"  ({sign}{abs(days)} {word})"
            else:
                tag = "  " + tr("(mesmo dia)")
            alt = format_time_of_day(t, with_seconds=bool(t % 60), twelve_hour=not twelve)
            self.r2.set_result(main + tag, alt)
            if record:
                op = "−" if self.minus.isChecked() else "+"
                self.record(f"{self.base.text()} {op} {self.delta.text()}", main + tag)
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.r2.set_error(error_text(exc))

    def clear(self):
        for w in (self.start, self.end, self.base, self.delta):
            w.clear()

    def main_result(self) -> str:
        return self.r1.text()
