"""Headless smoke test + screenshots of every page.

Usage:  QT_QPA_PLATFORM=offscreen python scripts/screenshots.py [output_dir]
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QDate, QDateTime, QSettings, QTime  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from temoprix.ui.context import AppContext  # noqa: E402
from temoprix.ui.main_window import MainWindow  # noqa: E402


def pump(app, n=5):
    for _ in range(n):
        app.processEvents()


def fill(win, app):
    """Put realistic data in every page and run the calculations."""
    p = win.goto("DurationPage")
    for sign, text in ((1, "01:30:00"), (1, "2h 45min"), (1, "90 min"), (-1, "00:20:30"),
                       (1, "1d 3h")):
        (p.btn_minus if sign < 0 else p.btn_plus).setChecked(True)
        p.free.setText(text)
        p.add_term()
    p.btn_plus.setChecked(True)
    p.fields["min"].setText("15")
    p.fields["s"].setText("30,5")
    p.calculate()
    assert p.main_result() == "32:40:00,5", p.main_result()

    p = win.goto("ConverterPage")
    p.value.setText("1")
    p.unit.setCurrentIndex(p.unit.findData("century"))
    p.calculate()

    p = win.goto("DecimalHoursPage")
    p.dec.setText("7,75")
    p.hms.setText("08:48")
    assert p.r1.text() == "07:45:00", p.r1.text()

    p = win.goto("DatesPage")
    p.diff.a.setDateTime(QDateTime(QDate(1990, 5, 15), QTime(8, 0)))
    p.diff.b.setDateTime(QDateTime(QDate(2026, 12, 2), QTime(17, 30)))
    p.diff.compute(True)

    p = win.goto("AgePage")
    p.birth.setDate(QDate(1995, 8, 21))
    p.ref.setDate(QDate(2026, 12, 2))
    p.calculate()

    p = win.goto("ClockPage")
    p.start.setText("22:00")
    p.end.setText("06:30")
    p.calculate()
    assert p.r1.text() == "08:30:00", p.r1.text()

    p = win.goto("TimesheetPage")
    p.fill_default()
    p.table.item(0, 4).setText("18:30")
    p.table.item(2, 4).setText("16:15")
    p.table.item(5, 1).setText("08:00")
    p.table.item(5, 2).setText("12:00")
    p.rate.setText("32,50")
    p.calculate()

    p = win.goto("TimezonePage")
    p.when.setDateTime(QDateTime(QDate(2026, 12, 2), QTime(9, 0)))
    p.src.setCurrentIndex(p.src.findData("America/Sao_Paulo"))
    p.dst.setCurrentIndex(p.dst.findData("Asia/Tokyo"))
    p.calculate()
    assert p.main_result().startswith("21:00:00"), p.main_result()

    p = win.goto("TimecodePage")
    p.calculate()
    assert p.main_result() == "01:00:03;00", p.main_result()

    p = win.goto("StopwatchPage")
    p.sw.accum = 83_456
    p.sw.laps = [41_200]
    p.sw.lap()
    p.sw._tick()


def shoot(win, app, out: Path, prefix: str = ""):
    names = {
        "DurationPage": "01-calculadora", "ConverterPage": "02-conversor",
        "DecimalHoursPage": "03-horas-decimais", "DatesPage": "04-datas", "AgePage": "05-idade",
        "ClockPage": "06-horarios", "TimesheetPage": "07-ponto", "TimezonePage": "08-fusos",
        "TimecodePage": "09-timecode", "StopwatchPage": "10-cronometro",
        "HistoryPage": "11-historico", "SettingsPage": "12-configuracoes",
    }
    files = []
    for i, page in enumerate(win.pages):
        win.nav.setCurrentRow(i)
        pump(app)
        f = out / f"{prefix}{names[type(page).__name__]}.png"
        win.grab().save(str(f))
        files.append(f)
    return files


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "screens")
    out.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    tmp = tempfile.mkdtemp()
    ctx = AppContext(QSettings(str(Path(tmp) / "t.ini"), QSettings.IniFormat))
    win = MainWindow(ctx)
    win.resize(1280, 900)
    win.show()
    pump(app)
    fill(win, app)
    files = shoot(win, app, out)
    # dates sub-tabs
    dp = win.goto("DatesPage")
    for i, n in ((1, "04b-datas-somar"), (2, "04c-datas-info"), (3, "04d-dias-uteis")):
        dp.tabs.setCurrentIndex(i)
        pump(app)
        win.grab().save(str(out / f"{n}.png"))
    dp.tabs.setCurrentIndex(0)
    # light theme
    ctx.set("theme", "light")
    win.goto("DurationPage")
    pump(app)
    win.grab().save(str(out / "13-tema-claro.png"))
    win.goto("TimesheetPage")
    pump(app)
    win.grab().save(str(out / "14-tema-claro-ponto.png"))
    ctx.set("theme", "dark")
    # English UI
    ctx.set("language", "en")
    pump(app, 10)
    new = app._temoprix_window
    new.resize(1280, 900)
    fill(new, app)
    new.goto("DurationPage")
    pump(app)
    new.grab().save(str(out / "15-english.png"))
    print(f"{len(files) + 6} screenshots in {out}")
    print("SMOKE OK")


if __name__ == "__main__":
    main()
