"""Age calculator with next birthday, totals, zodiac and "age on other planets"."""

from __future__ import annotations

from datetime import date
from fractions import Fraction

from PySide6.QtCore import QDate

from ...core import dates as D
from ..i18n import tr
from ..widgets import Card, Page, ResultCard, ValueTable, button, date_edit, grid
from .dates import fmt_date, plural, qdate

# orbital periods in Earth days
PLANETS = (("Mercúrio", Fraction("87.969")), ("Vênus", Fraction("224.701")),
           ("Marte", Fraction("686.980")), ("Júpiter", Fraction("4332.59")),
           ("Saturno", Fraction("10759.22")), ("Urano", Fraction("30688.5")),
           ("Netuno", Fraction("60182")))


class AgePage(Page):
    title = "Idade"
    subtitle = "Calcula a idade exata, quanto falta para o próximo aniversário e curiosidades."
    icon = "✦"

    def build(self):
        c = Card()
        self.birth = date_edit(False)
        self.birth.setDate(QDate(2000, 1, 1))
        self.ref = date_edit(False)
        c.add(grid([[tr("Data de nascimento"), self.birth],
                    [tr("Calcular na data"), self.ref,
                     button(tr("Hoje"), lambda: self.ref.setDate(QDate.currentDate()))]]))
        self.add(c)
        self.result = ResultCard(self.ctx, tr("Idade"))
        self.add(self.result)
        self.table = ValueTable(self.ctx, [tr("Informação"), tr("Valor")])
        self.table.setMinimumHeight(480)
        self.add(self.table)
        self.birth.dateChanged.connect(lambda _d: self._compute(False))
        self.ref.dateChanged.connect(lambda _d: self._compute(False))
        self._compute(False)

    def calculate(self):
        self._compute(True)

    def _compute(self, record: bool):
        b, r = qdate(self.birth), qdate(self.ref)
        lang = self.ctx.lang
        try:
            a = D.age(b, r)
        except ValueError:
            self.result.set_error(tr("A data de referência é anterior ao nascimento."))
            self.table.set_rows([])
            return
        main = ", ".join([plural(a.years, "ano", "anos"), plural(a.months, "mês", "meses")]) + \
            " " + tr("e") + " " + plural(a.days, "dia", "dias")
        if a.days_to_next_birthday == 0:
            sub = tr("Feliz aniversário! Hoje completa {n} anos.").format(n=a.years)
        else:
            sub = tr("Faltam {n} dias para o aniversário de {k} anos, em {d}.").format(
                n=a.days_to_next_birthday, k=a.next_age, d=fmt_date(a.next_birthday, lang))
        self.result.set_result(main, sub)
        rows = [
            [tr("Idade"), main],
            [tr("Nasceu numa"), D.weekday_name(b, lang)],
            [tr("Total de meses"), str(a.total_months)],
            [tr("Total de semanas"), f"{a.total_weeks} (+{a.total_days % 7} d)"],
            [tr("Total de dias"), self.ctx.num(a.total_days)],
            [tr("Total de horas (aprox.)"), self.ctx.num(a.total_hours)],
            [tr("Total de minutos (aprox.)"), self.ctx.num(a.total_hours * 60)],
            [tr("Total de segundos (aprox.)"), self.ctx.num(a.total_hours * 3600)],
            [tr("Próximo aniversário"), fmt_date(a.next_birthday, lang)],
            [tr("Dias até o próximo aniversário"), str(a.days_to_next_birthday)],
            [tr("Faz 10.000 dias em"), fmt_date(date.fromordinal(b.toordinal() + 10000), lang)],
            [tr("Signo"), D.zodiac_sign(b, lang)],
            [tr("Horóscopo chinês (aprox.)"), D.chinese_zodiac(b.year, lang)],
        ]
        for name, period in PLANETS:
            rows.append([tr("Idade em {p}").format(p=tr(name)),
                         self.ctx.num(Fraction(a.total_days) / period, 2) + " " + tr("anos")])
        self.table.set_rows(rows)
        if record:
            self.record(fmt_date(b, lang), main)

    def main_result(self) -> str:
        return self.result.text()
