"""Stopwatch with laps and countdown timer with alarm."""

from __future__ import annotations

from PySide6.QtCore import QElapsedTimer, Qt, QTimer
from PySide6.QtWidgets import (QApplication, QMessageBox, QProgressBar, QTabWidget, QVBoxLayout,
                               QWidget)

from ...core.parsing import ParseError
from ..i18n import error_text, tr
from ..widgets import Card, DurationEdit, Page, ValueTable, button, hbox, label


def _fmt(ms: int) -> str:
    neg = ms < 0
    ms = abs(ms)
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return ("-" if neg else "") + f"{h:02d}:{m:02d}:{s:02d}.{ms // 10:02d}"


class Stopwatch(QWidget):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.elapsed = QElapsedTimer()
        self.accum = 0
        self.running = False
        self.laps: list[int] = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 12, 0, 0)
        card = Card()
        self.display = label("00:00:00.00", "ResultBig")
        self.display.setAlignment(Qt.AlignCenter)
        self.display.setStyleSheet("font-size: 64px;")
        card.add(self.display)
        self.btn_start = button(tr("▶ Iniciar"), self.toggle, "Primary")
        self.btn_lap = button(tr("Volta"), self.lap)
        self.btn_reset = button(tr("↺ Zerar"), self.reset)
        card.add(hbox(None, self.btn_start, self.btn_lap, self.btn_reset, None))
        card.add(label(tr("Atalhos: Espaço inicia/pausa (com foco no botão), Esc zera."), "Hint"))
        lay.addWidget(card)
        self.table = ValueTable(ctx, [tr("Volta"), tr("Tempo da volta"), tr("Total")])
        lay.addWidget(self.table)
        self.timer = QTimer(self)
        self.timer.setInterval(31)
        self.timer.timeout.connect(self._tick)

    def total_ms(self) -> int:
        return self.accum + (self.elapsed.elapsed() if self.running else 0)

    def toggle(self):
        if self.running:
            self.accum += self.elapsed.elapsed()
            self.running = False
            self.timer.stop()
            self.btn_start.setText(tr("▶ Continuar"))
        else:
            self.elapsed.start()
            self.running = True
            self.timer.start()
            self.btn_start.setText(tr("❚❚ Pausar"))
        self._tick()

    def lap(self):
        total = self.total_ms()
        if not total:
            return
        prev = sum(self.laps)
        self.laps.append(total - prev)
        rows = []
        acc = 0
        for i, lp in enumerate(self.laps, 1):
            acc += lp
            rows.append([str(i), _fmt(lp), _fmt(acc)])
        self.table.set_rows(reversed(rows))

    def reset(self):
        self.running = False
        self.timer.stop()
        self.accum = 0
        self.laps.clear()
        self.table.set_rows([])
        self.btn_start.setText(tr("▶ Iniciar"))
        self._tick()

    def _tick(self):
        self.display.setText(_fmt(self.total_ms()))


class Countdown(QWidget):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.total = 0
        self.remaining_at_start = 0
        self.elapsed = QElapsedTimer()
        self.running = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 12, 0, 0)
        card = Card()
        self.input = DurationEdit(ctx, tr("ex.: 5 min, 1:30:00, 25min (pomodoro)"), "min")
        self.input.setText("5 min")
        presets = hbox(*[button(t, (lambda v=v: self._preset(v))) for t, v in
                         (("1 min", "1 min"), ("5 min", "5 min"), ("10 min", "10 min"),
                          ("25 min", "25 min"), ("1 h", "1 h"))], None)
        card.add(hbox(label(tr("Duração")), self.input))
        card.add(presets)
        self.display = label("00:05:00.00", "ResultBig")
        self.display.setAlignment(Qt.AlignCenter)
        self.display.setStyleSheet("font-size: 64px;")
        card.add(self.display)
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(10)
        card.add(self.bar)
        self.btn_start = button(tr("▶ Iniciar"), self.toggle, "Primary")
        card.add(hbox(None, self.btn_start, button(tr("↺ Zerar"), self.reset), None))
        self.msg = label("", "Error")
        card.add(self.msg)
        lay.addWidget(card)
        lay.addStretch(1)
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self._tick)

    def _preset(self, text):
        self.input.setText(text)
        self.reset()

    def remaining(self) -> int:
        if self.running:
            return self.remaining_at_start - self.elapsed.elapsed()
        return self.remaining_at_start

    def toggle(self):
        self.msg.setText("")
        if self.running:
            self.remaining_at_start = self.remaining()
            self.running = False
            self.timer.stop()
            self.btn_start.setText(tr("▶ Continuar"))
            return
        if self.remaining_at_start <= 0:
            try:
                d = self.input.value()
            except (ParseError, ValueError, ZeroDivisionError) as exc:
                self.msg.setText(error_text(exc))
                return
            self.total = int(d.seconds * 1000)
            self.remaining_at_start = self.total
            if self.total <= 0:
                return
        self.elapsed.start()
        self.running = True
        self.timer.start()
        self.btn_start.setText(tr("❚❚ Pausar"))

    def reset(self):
        self.running = False
        self.timer.stop()
        self.remaining_at_start = 0
        self.btn_start.setText(tr("▶ Iniciar"))
        try:
            ms = int(self.input.value().seconds * 1000)
        except (ParseError, ValueError, ZeroDivisionError):
            ms = 0
        self.display.setText(_fmt(ms))
        self.bar.setValue(0)

    def _tick(self):
        rem = self.remaining()
        if rem <= 0:
            self.running = False
            self.timer.stop()
            self.remaining_at_start = 0
            self.display.setText(_fmt(0))
            self.bar.setValue(1000)
            self.btn_start.setText(tr("▶ Iniciar"))
            self._alarm()
            return
        self.display.setText(_fmt(rem))
        if self.total:
            self.bar.setValue(int(1000 * (self.total - rem) / self.total))

    def _alarm(self):
        QApplication.beep()
        QApplication.alert(self.window(), 0)
        self.ctx.add_history(tr("Timer"), self.input.text(), tr("Tempo esgotado"))
        if not QApplication.platformName() == "offscreen":
            box = QMessageBox(QMessageBox.Information, "Temoprix", tr("Tempo esgotado!"),
                              QMessageBox.Ok, self.window())
            box.setWindowFlag(Qt.WindowStaysOnTopHint, True)
            box.show()


class StopwatchPage(Page):
    title = "Cronômetro e timer"
    subtitle = "Cronômetro com voltas e timer regressivo com alarme (ótimo para pomodoro)."
    icon = "◴"

    def build(self):
        self.tabs = QTabWidget()
        self.sw = Stopwatch(self.ctx)
        self.cd = Countdown(self.ctx)
        self.tabs.addTab(self.sw, tr("Cronômetro"))
        self.tabs.addTab(self.cd, tr("Timer"))
        self.add(self.tabs)

    def calculate(self):
        (self.sw if self.tabs.currentIndex() == 0 else self.cd).toggle()

    def clear(self):
        (self.sw if self.tabs.currentIndex() == 0 else self.cd).reset()

    def main_result(self) -> str:
        return (self.sw if self.tabs.currentIndex() == 0 else self.cd).display.text()
