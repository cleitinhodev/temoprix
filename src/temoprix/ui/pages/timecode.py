"""Video timecode calculator (SMPTE, drop-frame) for editors."""

from __future__ import annotations

from PySide6.QtWidgets import QButtonGroup, QComboBox, QLineEdit

from ...core.duration import Duration
from ...core.parsing import ParseError, parse_duration
from ...core.timecode import (FRAME_RATES, RATES, frames_to_seconds, frames_to_timecode,
                              seconds_to_frames, timecode_to_frames)
from ..i18n import error_text, tr
from ..widgets import Card, Page, ResultCard, ValueTable, button, grid, hbox, label


def rate_combo(default: str = "29.97df") -> QComboBox:
    c = QComboBox()
    for r in FRAME_RATES:
        c.addItem(r.label + " fps", r.key)
    c.setCurrentIndex(c.findData(default))
    return c


def tc_edit(text: str) -> QLineEdit:
    e = QLineEdit(text)
    e.setObjectName("BigInput")
    e.setPlaceholderText("01:00:00:00")
    return e


class TimecodePage(Page):
    title = "Timecode de vídeo"
    subtitle = ("Some e subtraia timecodes HH:MM:SS:FF, converta entre quadros, tempo real e "
                "outras taxas (23,976 / 24 / 25 / 29,97 drop-frame / 30 / 50 / 59,94 / 60…).")
    icon = "▶"

    def build(self):
        c = Card(tr("Calculadora de timecode"))
        self.rate = rate_combo()
        self.a = tc_edit("00:59:58;00")
        self.b = tc_edit("00:00:05;00")
        self.plus = button("+", name="OpButton")
        self.minus = button("−", name="OpButton")
        grp = QButtonGroup(self)
        for b in (self.plus, self.minus):
            b.setCheckable(True)
            grp.addButton(b)
        self.plus.setChecked(True)
        c.add(hbox(label(tr("Taxa de quadros")), self.rate, None))
        c.add(hbox(self.a, self.plus, self.minus, self.b))
        self.r1 = ResultCard(self.ctx, tr("Resultado"))
        c.add(self.r1)
        c.add(label(tr("Drop-frame usa “;” antes dos quadros. Em 29,97 DF os rótulos ;00 e ;01 são "
                       "pulados a cada minuto, exceto nos minutos múltiplos de 10."), "Hint",
                    wrap=True))
        self.add(c)

        c2 = Card(tr("Converter"))
        self.inp = QLineEdit("01:00:00;00")
        self.inp.setObjectName("BigInput")
        self.kind = QComboBox()
        self.kind.addItem(tr("Timecode"), "tc")
        self.kind.addItem(tr("Quadros (frames)"), "frames")
        self.kind.addItem(tr("Tempo real (ex.: 1h, 00:01:30,5)"), "time")
        c2.add(grid([[tr("Valor"), self.inp, self.kind]]))
        self.table = ValueTable(self.ctx, [tr("Taxa"), tr("Timecode"), tr("Quadros")])
        self.table.setMinimumHeight(400)
        self.info = label("", "ResultMid", wrap=True, selectable=True)
        c2.add(self.info)
        c2.add(self.table)
        self.add(c2)
        for w in (self.a, self.b, self.inp):
            w.textChanged.connect(lambda _t: self._compute(False))
        for w in (self.rate, self.kind):
            w.currentIndexChanged.connect(lambda _i: self._compute(False))
        self.plus.toggled.connect(lambda _c: self._compute(False))
        self._compute(False)

    def calculate(self):
        self._compute(True)

    def _compute(self, record: bool):
        rate = RATES[self.rate.currentData()]
        try:
            fa = timecode_to_frames(self.a.text(), rate)
            fb = timecode_to_frames(self.b.text(), rate)
            frames = fa - fb if self.minus.isChecked() else fa + fb
            tc = frames_to_timecode(frames, rate)
            secs = Duration(frames_to_seconds(frames, rate))
            self.r1.set_result(tc, tr("{f} quadros · {t} de tempo real").format(
                f=self.ctx.num(frames), t=self.ctx.clock(secs, 3)))
            if record:
                op = "−" if self.minus.isChecked() else "+"
                self.record(f"{self.a.text()} {op} {self.b.text()} @ {rate.label}", tc)
        except (ParseError, ValueError) as exc:
            self.r1.set_error(error_text(exc))
        # conversion table
        try:
            kind = self.kind.currentData()
            text = self.inp.text().strip()
            if kind == "tc":
                frames = timecode_to_frames(text, rate)
                seconds = frames_to_seconds(frames, rate)
            elif kind == "frames":
                frames = int(text.replace(".", "").replace(" ", ""))
                seconds = frames_to_seconds(frames, rate)
            else:
                seconds = parse_duration(text, "s").seconds
                frames = seconds_to_frames(seconds, rate)
            d = Duration(seconds)
            self.info.setText(tr("{tc} @ {r} = {f} quadros = {t} de tempo real").format(
                tc=frames_to_timecode(frames, rate), r=rate.label, f=self.ctx.num(frames),
                t=self.ctx.clock(d, 3)))
            rows = []
            for r in FRAME_RATES:
                fr = seconds_to_frames(seconds, r)
                rows.append([r.label + " fps", frames_to_timecode(fr, r), self.ctx.num(fr)])
            self.table.set_rows(rows)
        except (ParseError, ValueError) as exc:
            self.info.setText(error_text(exc))
            self.table.set_rows([])

    def main_result(self) -> str:
        return self.r1.text()
