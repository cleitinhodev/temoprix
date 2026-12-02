"""Duration calculator: list of +/- terms, unit fields, multiply/divide, signed results."""

from __future__ import annotations

from fractions import Fraction

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QButtonGroup, QCheckBox, QComboBox, QGridLayout,
                               QHeaderView, QLineEdit, QTableWidget, QTableWidgetItem)

from ...core.duration import Duration
from ...core.parsing import ParseError, parse_duration, parse_number
from ...core.units import BY_KEY
from ..i18n import error_text, tr
from ..widgets import (Card, DurationEdit, Page, ResultCard, ValueTable, button, hbox, label)

FIELD_UNITS = ("year", "month", "wk", "d", "h", "min", "s", "ms", "us", "ns")
TOTAL_UNITS = ("ns", "us", "ms", "s", "min", "h", "d", "wk", "month", "year", "decade",
               "century", "millennium")


class DurationPage(Page):
    title = "Calculadora de tempo"
    subtitle = ("Some e subtraia quantos tempos quiser, de nanossegundos a milênios. "
                "Digite livremente (1:30, 1h30m, 2d 3h, 500 ms…) ou use os campos por unidade.")
    icon = "±"

    def build(self):
        self.terms: list[tuple[int, str, Duration]] = []

        # ---- input card (keeps the big + / − of the original app)
        card = Card(tr("Novo tempo"))
        self.btn_plus = button("+", name="BigOp", tip=tr("Somar"))
        self.btn_minus = button("−", name="BigOp", tip=tr("Subtrair"))
        for b in (self.btn_plus, self.btn_minus):
            b.setCheckable(True)
        self.btn_plus.setChecked(True)
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        grp.addButton(self.btn_plus)
        grp.addButton(self.btn_minus)
        self.free = DurationEdit(self.ctx)
        self.free.setMinimumWidth(260)
        add_btn = button(tr("Adicionar ⏎"), lambda: self.add_term(), "Primary",
                         tr("Adiciona o tempo à lista (Enter)"))
        card.add(hbox(self.btn_plus, self.btn_minus, 12, self.free, add_btn))
        card.add(label(tr("Ou preencha os campos por unidade (vazio = 0):"), "Hint"))
        fields = QGridLayout()
        fields.setHorizontalSpacing(8)
        self.fields: dict[str, QLineEdit] = {}
        for i, key in enumerate(FIELD_UNITS):
            u = BY_KEY[key]
            lab = label(u.name(self.ctx.lang).capitalize(), "Muted")
            lab.setAlignment(Qt.AlignCenter)
            edit = QLineEdit()
            edit.setObjectName("UnitField")
            edit.setPlaceholderText("0")
            edit.setMinimumWidth(70)
            fields.addWidget(lab, (i // 5) * 2, i % 5)
            fields.addWidget(edit, (i // 5) * 2 + 1, i % 5)
            self.fields[key] = edit
        card.add(fields)
        self.input_error = label("", "Error", wrap=True)
        card.add(self.input_error)
        self.add(card)

        # ---- result right below the input (visible without scrolling)
        self.result = ResultCard(self.ctx, tr("Resultado"))
        self.add(self.result)

        # ---- list of terms
        lst = Card(tr("Lista de tempos"))
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr("Op."), tr("Entrada (editável)"),
                                              tr("HH:MM:SS"), tr("Acumulado")])
        self.table.verticalHeader().setVisible(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setMinimumHeight(170)
        self.table.itemChanged.connect(self._edited)
        self.table.cellDoubleClicked.connect(self._cell_dbl)
        lst.add(self.table)
        lst.add(hbox(button(tr("Inverter sinal"), self.toggle_selected),
                     button(tr("Remover"), self.remove_selected),
                     button(tr("Subir"), lambda: self.move_selected(-1)),
                     button(tr("Descer"), lambda: self.move_selected(1)),
                     None,
                     button(tr("Limpar lista"), self.clear, "Danger")))
        self.add(lst)

        # ---- final operation
        op = Card(tr("Operação sobre o total"))
        self.op_combo = QComboBox()
        self.op_combo.addItem(tr("Nenhuma"), "none")
        self.op_combo.addItem(tr("Multiplicar por número (×)"), "mul")
        self.op_combo.addItem(tr("Dividir por número (÷)"), "div")
        self.op_combo.addItem(tr("Dividir por um tempo (quantas vezes cabe)"), "ratio")
        self.op_combo.addItem(tr("Média dos tempos da lista"), "avg")
        self.op_value = QLineEdit()
        self.op_value.setPlaceholderText(tr("ex.: 3, 1,5, 1/3 ou 45 min"))
        self.op_value.returnPressed.connect(lambda: self.calculate())
        self.op_combo.currentIndexChanged.connect(lambda _i: self._op_changed())
        self.chk_abs = QCheckBox(tr("Resultado sem sinal (valor absoluto)"))
        self.chk_abs.toggled.connect(lambda _c: self._compute(False))
        op.add(hbox(self.op_combo, self.op_value, None, self.chk_abs))
        self.add(op)
        self._op_changed()

        self.add(hbox(button(tr("Calcular  (Enter)"), lambda: self.calculate(), "Primary"),
                      button(tr("Limpar  (Esc)"), lambda: self.clear()), stretch_end=True))

        self.totals = ValueTable(self.ctx, [tr("Total em"), tr("Valor"), tr("Símbolo")])
        tcard = Card(tr("Total em cada unidade"))
        tcard.add(self.totals)
        self.add(tcard)
        self.free.submitted.connect(lambda: self.on_enter())

    # ------------------------------------------------------------------
    def _op_changed(self):
        mode = self.op_combo.currentData()
        self.op_value.setEnabled(mode in ("mul", "div", "ratio"))
        self._compute(False)

    def _sign(self) -> int:
        return -1 if self.btn_minus.isChecked() else 1

    def _fields_duration(self) -> Duration | None:
        total = Fraction(0)
        used = False
        for key, edit in self.fields.items():
            text = edit.text().strip()
            if text:
                used = True
                total += parse_number(text) * BY_KEY[key].seconds(self.ctx.year_mode)
        return Duration(total) if used else None

    def _fields_text(self) -> str:
        parts = []
        for key, edit in self.fields.items():
            if edit.text().strip():
                parts.append(f"{edit.text().strip()} {BY_KEY[key].symbol}")
        return " ".join(parts)

    def on_enter(self):
        self.calculate()

    def add_term(self):
        self.input_error.setText("")
        try:
            if self.free.text().strip():
                text = self.free.text().strip()
                d = parse_duration(text, "h", self.ctx.year_mode)
            else:
                d = self._fields_duration()
                text = self._fields_text()
                if d is None:
                    raise ParseError("empty")
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.input_error.setText(error_text(exc))
            return
        self.terms.append((self._sign(), text, d))
        self.free.clear()
        for e in self.fields.values():
            e.clear()
        self.free.setFocus()
        self._refresh_table()
        self._compute(False)

    def _refresh_table(self):
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.terms))
        acc = Duration(0)
        for r, (sign, text, d) in enumerate(self.terms):
            acc = acc + (d if sign > 0 else -d)
            op = QTableWidgetItem("+" if sign > 0 else "−")
            op.setTextAlignment(Qt.AlignCenter)
            op.setFlags(op.flags() & ~Qt.ItemIsEditable)
            op.setToolTip(tr("Clique duas vezes para inverter o sinal"))
            self.table.setItem(r, 0, op)
            self.table.setItem(r, 1, QTableWidgetItem(text))
            for c, val in ((2, self.ctx.clock(d)), (3, self.ctx.clock(acc))):
                it = QTableWidgetItem(val)
                it.setFlags(it.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(r, c, it)
        self.table.blockSignals(False)

    def _edited(self, item: QTableWidgetItem):
        if item.column() != 1:
            return
        r = item.row()
        try:
            d = parse_duration(item.text(), "h", self.ctx.year_mode)
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.input_error.setText(error_text(exc))
            self._refresh_table()
            return
        sign = self.terms[r][0]
        self.terms[r] = (sign, item.text(), d)
        self._refresh_table()
        self._compute(False)

    def _cell_dbl(self, row, col):
        if col == 0:
            sign, text, d = self.terms[row]
            self.terms[row] = (-sign, text, d)
            self._refresh_table()
            self._compute(False)

    def _selected_rows(self) -> list[int]:
        return sorted({i.row() for i in self.table.selectedIndexes()})

    def toggle_selected(self):
        for r in self._selected_rows():
            s, t, d = self.terms[r]
            self.terms[r] = (-s, t, d)
        self._refresh_table()
        self._compute(False)

    def remove_selected(self):
        for r in reversed(self._selected_rows()):
            del self.terms[r]
        self._refresh_table()
        self._compute(False)

    def move_selected(self, step: int):
        rows = self._selected_rows()
        if len(rows) != 1:
            return
        r = rows[0]
        n = r + step
        if 0 <= n < len(self.terms):
            self.terms[r], self.terms[n] = self.terms[n], self.terms[r]
            self._refresh_table()
            self.table.selectRow(n)
            self._compute(False)

    # ------------------------------------------------------------------
    def expression(self) -> str:
        parts = []
        for i, (s, t, _d) in enumerate(self.terms):
            sym = "+" if s > 0 else "−"
            parts.append((sym + " " if i or s < 0 else "") + t)
        return " ".join(parts)

    def calculate(self):
        if self.free.text().strip() or any(e.text().strip() for e in self.fields.values()):
            self.add_term()  # include what is still typed in the inputs
            if self.input_error.text():
                return
        self._compute(True)

    def _compute(self, record: bool):
        if not hasattr(self, "totals"):
            return
        if not self.terms:
            self.result.set_result("00:00:00", tr("Adicione tempos à lista acima."),
                                   caption=tr("Resultado"))
            self.totals.set_rows([])
            return
        total = Duration.sum(d if s > 0 else -d for s, _t, d in self.terms)
        expr = self.expression()
        mode = self.op_combo.currentData()
        caption = tr("Resultado")
        ratio = None
        try:
            if mode in ("mul", "div"):
                factor = parse_number(self.op_value.text()) if self.op_value.text().strip() else None
                if factor is not None:
                    if mode == "mul":
                        total = total * factor
                        expr = f"({expr}) × {self.op_value.text().strip()}"
                    else:
                        total = total / factor
                        expr = f"({expr}) ÷ {self.op_value.text().strip()}"
            elif mode == "ratio" and self.op_value.text().strip():
                divisor = parse_duration(self.op_value.text(), "h", self.ctx.year_mode)
                ratio = total / divisor
                expr = f"({expr}) ÷ {self.op_value.text().strip()}"
            elif mode == "avg":
                total = total / len(self.terms)
                expr = f"{tr('média')}({expr})"
                caption = tr("Média")
        except (ParseError, ValueError, ZeroDivisionError) as exc:
            self.result.set_error(error_text(exc))
            return
        if self.chk_abs.isChecked():
            total = abs(total)
        if ratio is not None:
            main = self.ctx.num(ratio)
            whole = int(abs(ratio))
            rest = abs(total) - abs(parse_duration(self.op_value.text(), "h", self.ctx.year_mode)) * whole
            self.result.set_result(main, tr("O tempo total cabe {n} vez(es) inteiras; sobra {r}.")
                                   .format(n=whole, r=self.ctx.clock(rest)),
                                   caption=tr("Razão (número de vezes)"))
            self.totals.set_rows([])
            if record:
                self.record(expr, main)
            return
        main = self.ctx.clock(total)
        sub = self.ctx.verbose(total)
        extra = ""
        if total.seconds < 0:
            extra = tr("Resultado negativo: os tempos subtraídos são maiores que os somados.")
        self.result.set_result(main, sub, extra, caption=caption)
        rows = []
        for key in TOTAL_UNITS:
            u = BY_KEY[key]
            rows.append([u.name(self.ctx.lang).capitalize(),
                         self.ctx.num(total.total(u, self.ctx.year_mode)), u.symbol])
        self.totals.set_rows(rows)
        if record:
            self.record(expr, main)

    def clear(self):
        self.terms.clear()
        self.free.clear()
        for e in self.fields.values():
            e.clear()
        self.op_value.clear()
        self.op_combo.setCurrentIndex(0)
        self.input_error.setText("")
        self._refresh_table()
        self._compute(False)

    def main_result(self) -> str:
        return self.result.text()
