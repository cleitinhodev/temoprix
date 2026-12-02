"""Decimal hours ⇄ HH:MM:SS (payroll "centesimal" hours) with a reference table."""

from __future__ import annotations

from fractions import Fraction

from PySide6.QtWidgets import QLineEdit

from ...core.duration import Duration
from ...core.formatting import format_number
from ...core.parsing import ParseError, parse_duration, parse_number
from ..i18n import error_text, tr
from ..widgets import Card, Page, ResultCard, ValueTable, hbox, label


class DecimalHoursPage(Page):
    title = "Horas decimais"
    subtitle = ("Converte horas decimais (centesimais, usadas em folha de pagamento) em "
                "horas:minutos:segundos e vice-versa. Ex.: 1,75 h = 01:45:00.")
    icon = "◔"

    def build(self):
        c1 = Card(tr("Decimal → HH:MM:SS"))
        self.dec = QLineEdit()
        self.dec.setObjectName("BigInput")
        self.dec.setPlaceholderText(tr("ex.: 7,75"))
        c1.add(hbox(self.dec, label(tr("horas"))))
        self.r1 = ResultCard(self.ctx, tr("Tempo"))
        c1.add(self.r1)
        self.add(c1)

        c2 = Card(tr("HH:MM:SS → decimal"))
        self.hms = QLineEdit()
        self.hms.setObjectName("BigInput")
        self.hms.setPlaceholderText(tr("ex.: 07:45 ou 7h45m10s"))
        c2.add(self.hms)
        self.r2 = ResultCard(self.ctx, tr("Horas decimais"))
        c2.add(self.r2)
        self.add(c2)

        c3 = Card(tr("Tabela: minutos → fração de hora"))
        self.table = ValueTable(self.ctx, [tr("Minutos"), tr("Horas decimais"), tr("Centesimal")])
        rows = []
        for m in range(0, 61):
            frac = Fraction(m, 60)
            rows.append([f"{m:02d} min", format_number(frac, 6, self.ctx.sep),
                         format_number(frac, 2, self.ctx.sep)])
        self.table.set_rows(rows)
        self.table.setMinimumHeight(320)
        c3.add(self.table)
        self.add(c3)
        self.dec.textChanged.connect(lambda _t: self._from_decimal(False))
        self.hms.textChanged.connect(lambda _t: self._to_decimal(False))
        self.dec.returnPressed.connect(lambda: self._from_decimal(True))
        self.hms.returnPressed.connect(lambda: self._to_decimal(True))
        self.dec.setText("7,75")
        self.hms.setText("07:45:00")

    def _from_decimal(self, record: bool):
        text = self.dec.text().strip()
        if not text:
            self.r1.reset()
            return
        try:
            d = Duration(parse_number(text) * 3600)
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.r1.set_error(error_text(exc))
            return
        self.r1.set_result(self.ctx.clock(d), self.ctx.verbose(d, ("h", "min", "s", "ms")),
                           tr("{m} minutos · {s} segundos").format(
                               m=self.ctx.num(d.total("min")), s=self.ctx.num(d.total("s"))))
        if record:
            self.record(f"{text} h", self.ctx.clock(d))

    def _to_decimal(self, record: bool):
        text = self.hms.text().strip()
        if not text:
            self.r2.reset()
            return
        try:
            d = parse_duration(text, "h", self.ctx.year_mode)
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.r2.set_error(error_text(exc))
            return
        hours = d.total("h")
        self.r2.set_result(self.ctx.num(hours) + " h",
                           tr("Centesimal (2 casas): {c} h").format(c=self.ctx.num(hours, 2, False)),
                           tr("{m} minutos · {dd} dias").format(m=self.ctx.num(d.total("min")),
                                                                 dd=self.ctx.num(d.total("d"))))
        if record:
            self.record(text, self.ctx.num(hours) + " h")

    def calculate(self):
        if self.focusWidget() is self.hms:
            self._to_decimal(True)
        else:
            self._from_decimal(True)
            self._to_decimal(True)

    def clear(self):
        self.dec.clear()
        self.hms.clear()

    def main_result(self) -> str:
        return self.r2.text() if self.hms.hasFocus() else self.r1.text()
