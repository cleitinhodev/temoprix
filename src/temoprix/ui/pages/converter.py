"""Unit converter between every supported time unit (fs ... millennium)."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QLineEdit

from ...core.parsing import ParseError, parse_duration
from ...core.units import UNITS, YEAR_DAYS, YearMode
from ..i18n import error_text, tr
from ..widgets import Card, CopyButton, Page, ResultCard, ValueTable, hbox, label

YEAR_MODE_LABELS = {
    YearMode.GREGORIAN: "Gregoriano médio (365,2425 dias)",
    YearMode.JULIAN: "Juliano / astronômico (365,25 dias)",
    YearMode.COMMON: "Ano comum (365 dias)",
    YearMode.COMMERCIAL: "Comercial / bancário (360 dias)",
}


def year_mode_combo(ctx) -> QComboBox:
    combo = QComboBox()
    for mode, text in YEAR_MODE_LABELS.items():
        combo.addItem(tr(text), mode.value)
    combo.setCurrentIndex(max(0, combo.findData(ctx.year_mode.value)))
    combo.currentIndexChanged.connect(lambda _i: ctx.set("year_mode", combo.currentData()))
    combo.setToolTip(tr("Define quanto valem mês, ano, década, século e milênio nas conversões."))
    return combo


class ConverterPage(Page):
    title = "Conversor de unidades"
    subtitle = ("Converte entre 21 unidades de tempo, de femtossegundos a milênios, com aritmética "
                "exata. Aceita números (1,5) ou tempos compostos (1h30, 2 anos 3 meses).")
    icon = "⇄"

    def build(self):
        card = Card(tr("Valor"))
        self.value = QLineEdit("1")
        self.value.setObjectName("BigInput")
        self.unit = QComboBox()
        for u in UNITS:
            self.unit.addItem(f"{u.name(self.ctx.lang).capitalize()} ({u.symbol})", u.key)
        self.unit.setCurrentIndex(self.unit.findData("h"))
        self.mode = year_mode_combo(self.ctx)
        card.add(hbox(self.value, self.unit))
        card.add(hbox(label(tr("Convenção de mês/ano:")), self.mode, None))
        self.note = label("", "Hint", wrap=True)
        card.add(self.note)
        self.add(card)
        self.result = ResultCard(self.ctx, tr("Equivale a"))
        self.add(self.result)
        self.table = ValueTable(self.ctx, [tr("Unidade"), tr("Valor"), tr("Símbolo")])
        self.table.setMinimumHeight(560)
        t = Card(tr("Todas as unidades"))
        t.add(self.table)
        t.add(hbox(None, CopyButton(self.table.as_text, self.ctx, tr("Copiar tabela"))))
        self.add(t)
        self.value.textChanged.connect(lambda _t: self._compute(False))
        self.unit.currentIndexChanged.connect(lambda _i: self._compute(False))
        self.ctx.settingsChanged.connect(self._on_settings)
        self._compute(False)

    def _on_settings(self):
        self._compute(False)

    def calculate(self):
        self._compute(True)

    def _compute(self, record: bool):
        mode = self.ctx.year_mode
        days = YEAR_DAYS[mode]
        self.note.setText(tr("1 ano = {y} dias · 1 mês = {m} dias · 1 século = {c} dias").format(
            y=self.ctx.num(days), m=self.ctx.num(days / 12), c=self.ctx.num(days * 100)))
        text = self.value.text().strip()
        if not text:
            self.result.reset()
            self.table.set_rows([])
            return
        try:
            d = parse_duration(text, self.unit.currentData(), mode)
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.result.set_error(error_text(exc))
            return
        rows = []
        for u in UNITS:
            rows.append([u.name(self.ctx.lang).capitalize(), self.ctx.num(d.total(u, mode)),
                         u.symbol])
        self.table.set_rows(rows)
        self.result.set_result(self.ctx.clock(d), self.ctx.verbose(d), self.ctx.compact(d))
        if record:
            self.record(f"{text} [{self.unit.currentData()}]", self.ctx.clock(d))

    def clear(self):
        self.value.clear()

    def main_result(self) -> str:
        return self.result.text()
