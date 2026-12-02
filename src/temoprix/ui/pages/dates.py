"""Date & time calculator: difference, add/subtract periods, date info, business days."""

from __future__ import annotations

from datetime import date, datetime

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QLineEdit, QPlainTextEdit, QSpinBox,
                               QTabWidget, QWidget, QVBoxLayout)

from ...core import dates as D
from ...core.duration import Duration
from ...core.parsing import ParseError, parse_number
from ..i18n import error_text, tr
from ..widgets import (Card, Page, ResultCard, ValueTable, button, date_edit, grid, hbox, label)


def qdate(w) -> date:
    q = w.date()
    return date(q.year(), q.month(), q.day())


def qdatetime(w) -> datetime:
    q = w.dateTime()
    d, t = q.date(), q.time()
    return datetime(d.year(), d.month(), d.day(), t.hour(), t.minute(), t.second())


def fmt_date(d, lang: str, with_time: bool = False) -> str:
    base = d.strftime("%d/%m/%Y") if lang == "pt" else d.strftime("%Y-%m-%d")
    if with_time and isinstance(d, datetime):
        base += d.strftime(" %H:%M:%S")
    return f"{base} ({D.weekday_name(d, lang)})"


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {tr(one) if abs(n) == 1 else tr(many)}"


def holidays_for(ctx, years, optional: bool, custom_text: str = "") -> dict[date, str]:
    hol: dict[date, str] = {}
    for y in years:
        hol.update(D.brazil_holidays(y, optional))
    for d in D.parse_holiday_lines(custom_text, years):
        hol.setdefault(d, tr("Feriado personalizado"))
    return hol


class _Tab(QWidget):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.ctx = page.ctx
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 12, 0, 0)
        self.lay.setSpacing(12)
        self.build()

    def add(self, w):
        if isinstance(w, QWidget):
            self.lay.addWidget(w)
        else:
            self.lay.addLayout(w)
        return w


class DiffTab(_Tab):
    def build(self):
        c = Card()
        self.with_time = QCheckBox(tr("Incluir horário"))
        self.a = date_edit(True)
        self.b = date_edit(True)
        self.a.setDateTime(self.a.dateTime().addDays(-30))
        self.with_time.toggled.connect(self._toggle_time)
        self.optional = QCheckBox(tr("Considerar pontos facultativos (Carnaval, Corpus Christi…)"))
        c.add(grid([[tr("Data inicial"), self.a, button(tr("Hoje"), lambda: self._today(self.a))],
                    [tr("Data final"), self.b, button(tr("Hoje"), lambda: self._today(self.b))]]))
        c.add(hbox(self.with_time, button(tr("⇅ Inverter"), self.swap), None))
        c.add(self.optional)
        self.add(c)
        self.result = ResultCard(self.ctx, tr("Diferença"))
        self.add(self.result)
        self.table = ValueTable(self.ctx, [tr("Medida"), tr("Valor")])
        self.table.setMinimumHeight(420)
        self.add(self.table)
        for w in (self.a, self.b):
            w.dateTimeChanged.connect(lambda _d: self.compute(False))
        self.optional.toggled.connect(lambda _c: self.compute(False))
        self._toggle_time(False)

    def _today(self, w):
        from PySide6.QtCore import QDateTime
        w.setDateTime(QDateTime.currentDateTime() if self.with_time.isChecked()
                      else QDateTime(QDate.currentDate(), w.time()))

    def _toggle_time(self, on: bool):
        fmt = "dd/MM/yyyy" if self.ctx.lang == "pt" else "yyyy-MM-dd"
        for w in (self.a, self.b):
            w.setDisplayFormat(fmt + (" HH:mm:ss" if on else ""))
        self.compute(False)

    def swap(self):
        a, b = self.a.dateTime(), self.b.dateTime()
        self.a.setDateTime(b)
        self.b.setDateTime(a)

    def compute(self, record: bool):
        a, b = qdatetime(self.a), qdatetime(self.b)
        if not self.with_time.isChecked():
            a, b = a.replace(hour=0, minute=0, second=0), b.replace(hour=0, minute=0, second=0)
        cd = D.calendar_diff(a, b)
        parts = [plural(cd.years, "ano", "anos"), plural(cd.months, "mês", "meses"),
                 plural(cd.days, "dia", "dias")]
        if self.with_time.isChecked():
            parts.append(f"{cd.hours:02d}:{cd.minutes:02d}:{cd.seconds:02d}")
        main = ("-" if cd.sign < 0 else "") + ", ".join(parts)
        delta = b - a
        dur = Duration(delta.days * 86400 + delta.seconds)
        w, dd = divmod(abs(delta.days), 7)
        sub = (plural(w, "semana", "semanas") + " " + tr("e") + " " + plural(dd, "dia", "dias") +
               " · " + tr("{t} dias no total").format(t=self.ctx.num(dur.total("d"))))
        self.result.set_result(main, sub)
        da, db = a.date(), b.date()
        years = range(min(da, db).year, max(da, db).year + 1)
        hol = holidays_for(self.ctx, years, self.optional.isChecked()) if len(years) < 400 else {}
        bdays = D.business_days_between(da, db, set(hol)) if abs((db - da).days) < 400000 else None
        counts = D.weekday_counts(da, db)
        lo, hi = min(da, db), max(da, db)
        hol_in = sum(1 for h in hol if lo < h <= hi and h.weekday() < 5)
        rows = [
            [tr("Anos, meses e dias"), main],
            [tr("Total de meses completos"), str(cd.total_months * cd.sign)],
            [tr("Total de semanas"), self.ctx.num(dur.total("wk"))],
            [tr("Total de dias"), self.ctx.num(dur.total("d"))],
            [tr("Total de horas"), self.ctx.num(dur.total("h"))],
            [tr("Total de minutos"), self.ctx.num(dur.total("min"))],
            [tr("Total de segundos"), self.ctx.num(dur.total("s"))],
            [tr("Dias úteis (seg–sex, sem feriados nacionais)"),
             "—" if bdays is None else str(bdays)],
            [tr("Feriados em dias de semana no período"), str(hol_in)],
            [tr("Sábados e domingos"), str(counts[5] + counts[6])],
            [tr("Data inicial"), fmt_date(a if self.with_time.isChecked() else da, self.ctx.lang,
                                          self.with_time.isChecked())],
            [tr("Data final"), fmt_date(b if self.with_time.isChecked() else db, self.ctx.lang,
                                        self.with_time.isChecked())],
        ]
        self.table.set_rows(rows)
        if record:
            self.page.record(f"{fmt_date(da, self.ctx.lang)} → {fmt_date(db, self.ctx.lang)}", main)


class AddTab(_Tab):
    def build(self):
        c = Card()
        self.start = date_edit(True)
        self.plus = button("+", name="BigOp")
        self.minus = button("−", name="BigOp")
        grp = QButtonGroup(self)
        for b in (self.plus, self.minus):
            b.setCheckable(True)
            grp.addButton(b)
        self.plus.setChecked(True)
        self.spins: dict[str, QSpinBox] = {}
        cells = []
        for key, name in (("years", "Anos"), ("months", "Meses"), ("weeks", "Semanas"),
                          ("days", "Dias"), ("hours", "Horas"), ("minutes", "Minutos"),
                          ("seconds", "Segundos")):
            sp = QSpinBox()
            sp.setRange(0, 10_000_000 if key in ("hours", "minutes", "seconds") else 3_650_000)
            sp.valueChanged.connect(lambda _v: self.compute(False))
            self.spins[key] = sp
            cells.append((tr(name), sp))
        self.business = QCheckBox(tr("Contar “Dias” como dias úteis (pula fins de semana e feriados)"))
        c.add(hbox(label(tr("Data de partida")), self.start, None, self.plus, self.minus))
        c.add(grid([[n for n, _ in cells], [s for _, s in cells]]))
        c.add(self.business)
        self.add(c)
        self.result = ResultCard(self.ctx, tr("Nova data"))
        self.add(self.result)
        self.start.dateTimeChanged.connect(lambda _d: self.compute(False))
        self.plus.toggled.connect(lambda _c: self.compute(False))
        self.business.toggled.connect(lambda _c: self.compute(False))
        self.spins["days"].setValue(30)

    def compute(self, record: bool):
        start = qdatetime(self.start)
        v = {k: s.value() for k, s in self.spins.items()}
        sub = self.minus.isChecked()
        try:
            if self.business.isChecked():
                base = D.add_period(start, years=v["years"], months=v["months"], weeks=v["weeks"],
                                    hours=v["hours"], minutes=v["minutes"], seconds=v["seconds"],
                                    subtract=sub)
                years = range(base.year - 1, base.year + 2 + v["days"] // 200)
                hol = set(holidays_for(self.ctx, years, False))
                newd = D.add_business_days(base.date(), -v["days"] if sub else v["days"], hol)
                out = datetime.combine(newd, base.time())
            else:
                out = D.add_period(start, subtract=sub, **v)
        except (OverflowError, ValueError) as exc:
            self.result.set_error(error_text(OverflowError(str(exc))))
            return
        show_time = any(v[k] for k in ("hours", "minutes", "seconds")) or start.time() != datetime.min.time()
        main = fmt_date(out, self.ctx.lang, show_time)
        info = D.date_info(out.date())
        self.result.set_result(main, tr("Dia {doy} do ano · semana ISO {w}").format(
            doy=info.day_of_year, w=info.iso_week),
            tr("Diferença real: {d} dias").format(d=self.ctx.num(
                Duration(int((out - start).total_seconds())).total("d"))))
        if record:
            op = "−" if sub else "+"
            per = ", ".join(f"{val} {k}" for k, val in v.items() if val)
            self.page.record(f"{fmt_date(start, self.ctx.lang, True)} {op} {per}", main)


class InfoTab(_Tab):
    def build(self):
        c = Card()
        self.d = date_edit(False)
        c.add(hbox(label(tr("Data")), self.d, button(tr("Hoje"),
              lambda: self.d.setDate(QDate.currentDate())), None))
        self.add(c)
        self.result = ResultCard(self.ctx, tr("Dia da semana"))
        self.add(self.result)
        self.table = ValueTable(self.ctx, [tr("Informação"), tr("Valor")])
        self.table.setMinimumHeight(440)
        self.add(self.table)
        self.d.dateChanged.connect(lambda _d: self.compute(False))

    def compute(self, record: bool):
        d = qdate(self.d)
        i = D.date_info(d)
        hol = D.brazil_holidays(d.year, True)
        lang = self.ctx.lang
        yes, no = tr("Sim"), tr("Não")
        self.result.set_result(D.weekday_name(d, lang).capitalize(), fmt_date(d, lang))
        today = date.today()
        rows = [
            [tr("Dia da semana"), D.weekday_name(d, lang)],
            [tr("Dia do ano"), f"{i.day_of_year} / {i.days_in_year}"],
            [tr("Dias restantes no ano"), str(i.days_left_in_year)],
            [tr("Semana ISO"), f"{i.iso_week} ({i.iso_year}-W{i.iso_week:02d}-{i.iso_weekday})"],
            [tr("Trimestre / semestre"), f"T{i.quarter} / S{i.semester}"],
            [tr("Ano bissexto"), yes if i.leap_year else no],
            [tr("Dias no mês"), str(i.days_in_month)],
            [tr("Feriado / ponto facultativo"), hol.get(d, "—")],
            [tr("Dia útil"), yes if D.is_business_day(d, set(D.brazil_holidays(d.year))) else no],
            [tr("Dias a partir de hoje"), str((d - today).days)],
            [tr("Páscoa neste ano"), fmt_date(D.easter(d.year), lang)],
            [tr("Dia juliano (JDN)"), str(i.julian_day)],
            [tr("Timestamp Unix (00:00 UTC)"), str(i.unix_timestamp)],
            [tr("Formato ISO 8601"), d.isoformat()],
        ]
        self.table.set_rows(rows)
        if record:
            self.page.record(fmt_date(d, lang), D.weekday_name(d, lang))


class BusinessTab(_Tab):
    def build(self):
        c = Card(tr("Contar dias úteis entre duas datas"))
        self.a = date_edit(False)
        self.b = date_edit(False)
        self.b.setDate(QDate.currentDate().addDays(30))
        self.inc_start = QCheckBox(tr("Contar o dia inicial"))
        self.inc_end = QCheckBox(tr("Contar o dia final"))
        self.inc_end.setChecked(True)
        self.optional = QCheckBox(tr("Pontos facultativos também não são úteis"))
        self.sat = QCheckBox(tr("Sábado é dia útil"))
        c.add(grid([[tr("De"), self.a, tr("Até"), self.b]]))
        c.add(hbox(self.inc_start, self.inc_end, self.optional, self.sat, None))
        c.add(label(tr("Feriados extras (estaduais/municipais), um por linha: dd/mm/aaaa ou dd/mm "
                       "para todo ano. Texto após a data é comentário."), "Hint", wrap=True))
        self.custom = QPlainTextEdit()
        self.custom.setPlaceholderText("25/01 Aniversário de São Paulo\n09/07/2026 Revolução Constitucionalista")
        self.custom.setFixedHeight(80)
        c.add(self.custom)
        self.add(c)
        self.result = ResultCard(self.ctx, tr("Dias úteis"))
        self.add(self.result)

        c2 = Card(tr("Somar dias úteis a uma data"))
        self.start = date_edit(False)
        self.n = QLineEdit("10")
        self.n.setPlaceholderText(tr("ex.: 10 ou -5"))
        c2.add(hbox(label(tr("Data")), self.start, label(tr("± dias úteis")), self.n, None))
        self.result2 = ResultCard(self.ctx, tr("Data resultante"))
        c2.add(self.result2)
        self.add(c2)
        self.table = ValueTable(self.ctx, [tr("Feriado no período"), tr("Data")])
        self.add(self.table)
        for w in (self.a, self.b, self.start):
            w.dateChanged.connect(lambda _d: self.compute(False))
        for chk in (self.inc_start, self.inc_end, self.optional, self.sat):
            chk.toggled.connect(lambda _c: self.compute(False))
        self.custom.textChanged.connect(lambda: self.compute(False))
        self.n.textChanged.connect(lambda _t: self.compute(False))

    def compute(self, record: bool):
        a, b = qdate(self.a), qdate(self.b)
        weekend = (6,) if self.sat.isChecked() else (5, 6)
        years = range(min(a, b).year, max(a, b).year + 2)
        hol = holidays_for(self.ctx, years, self.optional.isChecked(), self.custom.toPlainText())
        n = D.business_days_between(a, b, set(hol), self.inc_start.isChecked(),
                                    self.inc_end.isChecked(), weekend)
        total = abs((b - a).days)
        self.result.set_result(plural(n, "dia útil", "dias úteis"),
                               tr("{t} dias corridos entre as datas").format(t=total))
        lo, hi = min(a, b), max(a, b)
        rows = [[name, fmt_date(d, self.ctx.lang)] for d, name in sorted(hol.items())
                if lo <= d <= hi]
        self.table.set_rows(rows)
        try:
            k = int(parse_number(self.n.text())) if self.n.text().strip() else 0
            s = qdate(self.start)
            yrs = range(s.year - 1 - abs(k) // 200, s.year + 2 + abs(k) // 200)
            hol2 = holidays_for(self.ctx, yrs, self.optional.isChecked(), self.custom.toPlainText())
            out = D.add_business_days(s, k, set(hol2), weekend)
            self.result2.set_result(fmt_date(out, self.ctx.lang),
                                    tr("{t} dias corridos").format(t=(out - s).days))
        except (ParseError, ValueError, OverflowError) as exc:
            self.result2.set_error(error_text(exc))
        if record:
            self.page.record(f"{fmt_date(a, self.ctx.lang)} → {fmt_date(b, self.ctx.lang)}",
                             plural(n, "dia útil", "dias úteis"))


class DatesPage(Page):
    title = "Datas"
    subtitle = ("Diferença entre datas, somar ou subtrair períodos com meses e anos reais do "
                "calendário, informações da data e dias úteis com feriados nacionais.")
    icon = "▦"

    def build(self):
        self.tabs = QTabWidget()
        self.diff = DiffTab(self)
        self.addt = AddTab(self)
        self.info = InfoTab(self)
        self.biz = BusinessTab(self)
        self.tabs.addTab(self.diff, tr("Diferença"))
        self.tabs.addTab(self.addt, tr("Somar / subtrair"))
        self.tabs.addTab(self.info, tr("Informações da data"))
        self.tabs.addTab(self.biz, tr("Dias úteis"))
        self.add(self.tabs)
        for t in (self.diff, self.addt, self.info, self.biz):
            t.compute(False)

    def current(self):
        return self.tabs.currentWidget()

    def calculate(self):
        self.current().compute(True)

    def main_result(self) -> str:
        return self.current().result.text()
