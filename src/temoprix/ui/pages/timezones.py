"""Time-zone converter + world clock for the chosen instant."""

from __future__ import annotations

from datetime import datetime, timezone

from PySide6.QtCore import QDateTime, Qt
from PySide6.QtWidgets import QComboBox, QCompleter

from ...core import timezones as TZ
from ..i18n import tr
from ..widgets import Card, Page, ResultCard, ValueTable, button, date_edit, grid
from .dates import fmt_date, qdatetime


def zone_combo(ctx, current: str) -> QComboBox:
    combo = QComboBox()
    combo.setEditable(True)
    combo.setInsertPolicy(QComboBox.NoInsert)
    lang = ctx.lang
    seen = set()
    for zid, pt, en in TZ.COMMON_ZONES:
        combo.addItem(f"★ {pt if lang == 'pt' else en} — {zid}", zid)
        seen.add(zid)
    combo.insertSeparator(combo.count())
    for zid in TZ.all_zones():
        if zid not in seen:
            combo.addItem(zid, zid)
    comp = QCompleter(combo.model(), combo)
    comp.setFilterMode(Qt.MatchContains)
    comp.setCaseSensitivity(Qt.CaseInsensitive)
    combo.setCompleter(comp)
    combo.setCurrentIndex(max(0, combo.findData(current)))
    combo.setMinimumWidth(320)
    return combo


def local_zone_name() -> str:
    from PySide6.QtCore import QTimeZone
    try:
        zid = bytes(QTimeZone.systemTimeZoneId()).decode()
    except Exception:  # noqa: BLE001
        zid = ""
    return zid if zid in TZ.all_zones() else "America/Sao_Paulo"


class TimezonePage(Page):
    title = "Fusos horários"
    subtitle = ("Converte um horário entre fusos do mundo inteiro (banco IANA, com horário de "
                "verão) e mostra a mesma hora em várias cidades.")
    icon = "⊕"

    def build(self):
        c = Card()
        self.when = date_edit(True)
        self.src = zone_combo(self.ctx, local_zone_name())
        self.dst = zone_combo(self.ctx, "Europe/Lisbon")
        c.add(grid([[tr("Data e hora"), self.when, button(tr("Agora"), self.now)],
                    [tr("No fuso"), self.src, button(tr("⇅ Inverter"), self.swap)],
                    [tr("Converter para"), self.dst, None]]))
        self.add(c)
        self.result = ResultCard(self.ctx, tr("Horário convertido"))
        self.add(self.result)
        self.world = ValueTable(self.ctx, [tr("Cidade / fuso"), tr("Horário"), tr("UTC")])
        self.world.setMinimumHeight(520)
        wc = Card(tr("Relógio mundial (mesmo instante)"))
        wc.add(self.world)
        self.add(wc)
        self.when.dateTimeChanged.connect(lambda _d: self._compute(False))
        self.src.currentIndexChanged.connect(lambda _i: self._compute(False))
        self.dst.currentIndexChanged.connect(lambda _i: self._compute(False))
        self._compute(False)

    def now(self):
        self.when.setDateTime(QDateTime.currentDateTime())

    def swap(self):
        a, b = self.src.currentIndex(), self.dst.currentIndex()
        self.src.setCurrentIndex(b)
        self.dst.setCurrentIndex(a)

    def calculate(self):
        self._compute(True)

    def _fmt(self, dt: datetime) -> str:
        return fmt_date(dt.replace(tzinfo=None), self.ctx.lang, True)

    def _compute(self, record: bool):
        src_id, dst_id = self.src.currentData(), self.dst.currentData()
        if not src_id or not dst_id:
            return
        naive = qdatetime(self.when)
        try:
            s, d = TZ.convert(naive, src_id, dst_id)
        except Exception as exc:  # noqa: BLE001 - invalid zone typed by user
            self.result.set_error(str(exc))
            return
        main = d.local.strftime("%H:%M:%S")
        day_shift = (d.local.date() - naive.date()).days
        if day_shift:
            main += f"  ({'+' if day_shift > 0 else '−'}{abs(day_shift)} " + \
                (tr("dia") if abs(day_shift) == 1 else tr("dias")) + ")"
        diff = d.local.utcoffset() - s.local.utcoffset()
        hours = diff.total_seconds() / 3600
        notes = []
        if s.nonexistent:
            notes.append(tr("Atenção: esse horário não existe na origem (pulado pelo horário de verão)."))
        if s.ambiguous:
            notes.append(tr("Atenção: esse horário acontece duas vezes na origem (fim do horário de "
                            "verão); usando a primeira ocorrência."))
        self.result.set_result(
            main,
            f"{self._fmt(d.local)} · {d.offset} {d.abbreviation}" +
            (" · " + tr("horário de verão") if d.dst else ""),
            tr("Diferença: {h} h em relação à origem ({o}).").format(
                h=("+" if hours > 0 else "") + self.ctx.num(hours, 2, False), o=s.offset) +
            ("  " + " ".join(notes) if notes else ""))
        instant = s.local.astimezone(timezone.utc)
        rows = []
        for zid, pt, en in TZ.COMMON_ZONES:
            local = instant.astimezone(TZ.zone(zid))
            rows.append([pt if self.ctx.lang == "pt" else en, self._fmt(local),
                         TZ.format_offset(local.utcoffset())])
        self.world.set_rows(rows)
        if record:
            self.record(f"{self._fmt(naive)} {src_id} → {dst_id}", f"{main} ({d.offset})")

    def main_result(self) -> str:
        return self.result.text()
