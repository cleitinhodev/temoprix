"""Work hours / timesheet: punches, daily & weekly totals, hour bank, overtime and pay."""

from __future__ import annotations

import csv
import io

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QFileDialog, QHeaderView, QLineEdit,
                               QTableWidget, QTableWidgetItem)

from ...core.duration import Duration
from ...core.parsing import ParseError, parse_duration, parse_number
from ...core.timesheet import WorkDay, summarize
from ..i18n import error_text, tr
from ..widgets import Card, Page, ResultCard, ValueTable, button, grid, hbox, label

DAYS = ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")
PAIRS = 3
FIRST_RESULT_COL = 1 + 2 * PAIRS


class TimesheetPage(Page):
    title = "Ponto e jornada"
    subtitle = ("Registre entradas e saídas (até 3 períodos por dia, turnos noturnos viram a "
                "meia-noite). Calcula total, banco de horas, horas extras e valor a receber.")
    icon = "☰"

    def build(self):
        cfg = Card(tr("Configuração"))
        self.expected = QLineEdit("8:00")
        self.rate = QLineEdit("")
        self.rate.setPlaceholderText(tr("ex.: 25,50"))
        self.extra = QLineEdit("50")
        self.brk = QLineEdit("")
        self.brk.setPlaceholderText(tr("ex.: 15 min"))
        self.sat = QLineEdit("4:00")
        self.sun = QLineEdit("0")
        self.extra_sun = QLineEdit("100")
        cfg.add(grid([[tr("Jornada (seg–sex)"), self.expected, tr("Valor da hora (R$)"), self.rate],
                      [tr("Jornada de sábado"), self.sat, tr("Adicional de hora extra (%)"),
                       self.extra],
                      [tr("Jornada de domingo"), self.sun, tr("Adicional no domingo (%)"),
                       self.extra_sun],
                      [tr("Desconto fixo por dia trabalhado"), self.brk, None, None]]))
        self.add(cfg)

        tcard = Card(tr("Batidas da semana"))
        headers = [tr("Dia")]
        for i in range(1, PAIRS + 1):
            headers += [tr("Entrada {n}").format(n=i), tr("Saída {n}").format(n=i)]
        headers += [tr("Total"), tr("Saldo")]
        self.table = QTableWidget(len(DAYS), len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.verticalHeader().hide()
        self.table.setSelectionMode(QAbstractItemView.ContiguousSelection)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.Stretch)
        self.table.setMinimumHeight(300)
        for r, day in enumerate(DAYS):
            self._set_day_row(r, tr(day))
        self.table.itemChanged.connect(lambda _i: self._compute(False))
        tcard.add(self.table)
        tcard.add(hbox(button(tr("Preencher padrão (seg–sex 08–12 / 13–17)"), self.fill_default),
                       button(tr("+ Linha"), self.add_row), button(tr("− Linha"), self.del_row),
                       None, button(tr("Exportar CSV"), self.export_csv),
                       button(tr("Limpar"), self.clear, "Danger")))
        tcard.add(label(tr("Dica: dias sem batidas são folga e não contam como jornada esperada. "
                           "Use 08:00, 8h ou 0800."), "Hint", wrap=True))
        self.add(tcard)

        self.result = ResultCard(self.ctx, tr("Total trabalhado"))
        self.add(self.result)
        self.summary = ValueTable(self.ctx, [tr("Resumo"), tr("Valor")])
        self.summary.setMinimumHeight(330)
        self.add(self.summary)
        for w in (self.expected, self.rate, self.extra, self.brk, self.sat, self.sun,
                  self.extra_sun):
            w.textChanged.connect(lambda _t: self._compute(False))
        self._compute(False)

    def _set_day_row(self, r: int, name: str):
        self.table.blockSignals(True)
        it = QTableWidgetItem(name)
        self.table.setItem(r, 0, it)
        for c in range(1, FIRST_RESULT_COL):
            self.table.setItem(r, c, QTableWidgetItem(""))
        for c in (FIRST_RESULT_COL, FIRST_RESULT_COL + 1):
            res = QTableWidgetItem("")
            res.setFlags(res.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(r, c, res)
        self.table.blockSignals(False)

    def add_row(self):
        r = self.table.rowCount()
        self.table.insertRow(r)
        self._set_day_row(r, tr("Dia {n}").format(n=r + 1))
        self._compute(False)

    def del_row(self):
        if self.table.rowCount() > 1:
            self.table.removeRow(self.table.rowCount() - 1)
            self._compute(False)

    def fill_default(self):
        self.table.blockSignals(True)
        for r in range(min(5, self.table.rowCount())):
            for c, v in enumerate(("08:00", "12:00", "13:00", "17:00"), start=1):
                self.table.item(r, c).setText(v)
        self.table.blockSignals(False)
        self._compute(False)

    def _cell(self, r, c) -> str:
        it = self.table.item(r, c)
        return it.text().strip() if it else ""

    def _days(self) -> list[WorkDay]:
        brk_text = self.brk.text().strip()
        brk = parse_duration(brk_text, "min") if brk_text else Duration(0)
        sat = parse_duration(self.sat.text() or "0", "h")
        sun = parse_duration(self.sun.text() or "0", "h")
        sun_pct = parse_number(self.extra_sun.text()) if self.extra_sun.text().strip() else None
        days = []
        for r in range(self.table.rowCount()):
            punches = [(self._cell(r, 1 + 2 * p), self._cell(r, 2 + 2 * p)) for p in range(PAIRS)]
            has = any(a or b for a, b in punches)
            day = WorkDay(self._cell(r, 0), punches, brk if has else Duration(0))
            if r == 5:
                day.expected = sat
            elif r == 6:
                day.expected = sun
                day.overtime_percent = sun_pct
            days.append(day)
        return days

    def calculate(self):
        self._compute(True)

    def _compute(self, record: bool):
        try:
            expected = parse_duration(self.expected.text() or "0", "h")
            rate = parse_number(self.rate.text()) if self.rate.text().strip() else 0
            extra = parse_number(self.extra.text()) if self.extra.text().strip() else 0
            res = summarize(self._days(), expected, rate, extra)
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.result.set_error(error_text(exc))
            return
        self.table.blockSignals(True)
        for r, day in enumerate(res.days):
            has = any(self._cell(r, c) for c in range(1, FIRST_RESULT_COL))
            self.table.item(r, FIRST_RESULT_COL).setText(self.ctx.clock(day.worked, 0) if has else "")
            bal = self.ctx.clock(day.balance, 0) if has else ""
            if has and day.balance.seconds > 0:
                bal = "+" + bal
            self.table.item(r, FIRST_RESULT_COL + 1).setText(bal)
        self.table.blockSignals(False)
        money = lambda v: "R$ " + self.ctx.num(v, 2, False)  # noqa: E731
        bal = res.balance
        self.result.set_result(
            self.ctx.clock(res.total, 0),
            tr("{h} horas decimais · banco de horas {b}").format(
                h=self.ctx.num(res.total.total("h"), 2), b=("+" if bal.seconds > 0 else "") +
                self.ctx.clock(bal, 0)),
            (tr("Valor estimado: {v}").format(v=money(res.pay_total)) if rate else ""))
        rows = [
            [tr("Total trabalhado"), self.ctx.clock(res.total, 0)],
            [tr("Total em horas decimais"), self.ctx.num(res.total.total("h"), 4)],
            [tr("Jornada esperada"), self.ctx.clock(res.expected, 0)],
            [tr("Banco de horas (saldo)"), ("+" if bal.seconds > 0 else "") + self.ctx.clock(bal, 0)],
            [tr("Horas normais"), self.ctx.clock(res.regular, 0)],
            [tr("Horas extras"), self.ctx.clock(res.overtime, 0)],
            [tr("Horas faltantes"), self.ctx.clock(res.missing, 0)],
            [tr("Dias trabalhados"), str(sum(1 for d in res.days if d.worked.seconds))],
        ]
        worked_days = [d for d in res.days if d.worked.seconds]
        if worked_days:
            avg = Duration.sum(d.worked for d in worked_days) / len(worked_days)
            rows.append([tr("Média por dia trabalhado"), self.ctx.clock(avg, 0)])
        if rate:
            rows += [[tr("Valor das horas normais"), money(res.pay_regular)],
                     [tr("Valor das horas extras"), money(res.pay_overtime)],
                     [tr("Valor total"), money(res.pay_total)]]
        self.summary.set_rows(rows)
        if record:
            self.record(tr("Semana ({n} dias)").format(n=len(worked_days)),
                        self.ctx.clock(res.total, 0))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("Exportar CSV"), "temoprix-ponto.csv",
                                              "CSV (*.csv)")
        if not path:
            return
        buf = io.StringIO()
        w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
        w.writerow([self.table.horizontalHeaderItem(c).text()
                    for c in range(self.table.columnCount())])
        for r in range(self.table.rowCount()):
            w.writerow([self._cell(r, c) for c in range(self.table.columnCount())])
        w.writerow([])
        for r in range(self.summary.rowCount()):
            w.writerow([self.summary.item(r, 0).text(), self.summary.item(r, 1).text()])
        with open(path, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write(buf.getvalue())
        self.ctx.toast.emit(tr("Arquivo salvo: {p}").format(p=path))

    def clear(self):
        self.table.blockSignals(True)
        for r in range(self.table.rowCount()):
            for c in range(1, self.table.columnCount()):
                self.table.item(r, c).setText("")
        self.table.blockSignals(False)
        self._compute(False)

    def main_result(self) -> str:
        return self.result.text()
