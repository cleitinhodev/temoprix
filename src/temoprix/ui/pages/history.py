"""History of calculations, with copy and CSV export."""

from __future__ import annotations

from PySide6.QtWidgets import QAbstractItemView, QFileDialog, QHeaderView, QTableWidget, \
    QTableWidgetItem

from ..i18n import tr
from ..widgets import Card, Page, button, copy_to_clipboard, hbox, label


class HistoryPage(Page):
    title = "Histórico"
    subtitle = ("Cada cálculo confirmado (Enter ou botão Calcular) fica salvo aqui. "
                "Exporte para CSV e abra no Excel ou no Google Planilhas.")
    icon = "↺"

    def build(self):
        c = Card()
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr("Data/hora"), tr("Ferramenta"), tr("Cálculo"),
                                              tr("Resultado")])
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setMinimumHeight(480)
        self.table.cellDoubleClicked.connect(
            lambda r, _c: copy_to_clipboard(self.table.item(r, 3).text(), self.ctx))
        c.add(self.table)
        self.count = label("", "Hint")
        c.add(hbox(self.count, None, button(tr("Copiar selecionados"), self.copy_selected),
                   button(tr("Exportar CSV…"), self.export_csv),
                   button(tr("Limpar histórico"), self.clear_all, "Danger")))
        self.add(c)
        self.ctx.historyChanged.connect(self.refresh)
        self.refresh()

    def refresh(self):
        entries = self.ctx.history.entries
        self.table.setRowCount(len(entries))
        for r, e in enumerate(entries):
            for c, v in enumerate((e.timestamp, e.tool, e.expression, e.result)):
                self.table.setItem(r, c, QTableWidgetItem(v))
        self.count.setText(tr("{n} cálculo(s) no histórico").format(n=len(entries)))

    def copy_selected(self):
        rows = sorted({i.row() for i in self.table.selectedIndexes()})
        lines = ["\t".join(self.table.item(r, c).text() for c in range(4)) for r in rows]
        if lines:
            copy_to_clipboard("\n".join(lines), self.ctx)

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("Exportar CSV"), "temoprix-historico.csv",
                                              "CSV (*.csv)")
        if path:
            self.save_csv(path)

    def save_csv(self, path: str):
        headers = (tr("Data/hora"), tr("Ferramenta"), tr("Cálculo"), tr("Resultado"))
        delim = ";" if self.ctx.sep == "," else ","
        with open(path, "w", encoding="utf-8-sig", newline="") as fh:
            fh.write(self.ctx.history.to_csv(delim, headers))
        self.ctx.toast.emit(tr("Arquivo salvo: {p}").format(p=path))

    def clear_all(self):
        self.ctx.clear_history()

    def main_result(self) -> str:
        e = self.ctx.history.entries
        return e[0].result if e else ""
