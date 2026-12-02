"""Headless GUI smoke test: builds every page and runs every calculation."""

import os
import sys
from pathlib import Path

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.fixture(scope="module")
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture()
def window(app, tmp_path):
    from PySide6.QtCore import QSettings
    from temoprix.ui.context import AppContext
    from temoprix.ui.main_window import MainWindow
    ctx = AppContext(QSettings(str(tmp_path / "t.ini"), QSettings.IniFormat))
    win = MainWindow(ctx)
    win.show()
    app.processEvents()
    yield win
    for w in {win, getattr(app, "_temoprix_window", win)}:
        try:
            app.removeEventFilter(w.key_filter)
            w.close()
            w.deleteLater()
        except RuntimeError:  # already deleted by a rebuild
            pass
    from PySide6.QtCore import QCoreApplication, QEvent
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()


def test_every_page_calculates_and_clears(window, app):
    for i, page in enumerate(window.pages):
        window.nav.setCurrentRow(i)
        app.processEvents()
        page.calculate()
        page.main_result()
        page.clear()
    assert window.ctx.history.entries  # calculations were recorded


def test_realistic_flow(window, app):
    import screenshots
    screenshots.fill(window, app)
    hp = window.goto("HistoryPage")
    assert hp.table.rowCount() >= 5


def test_history_csv_export(window, app, tmp_path):
    window.ctx.add_history("x", "1h", "01:00:00")
    hp = window.goto("HistoryPage")
    out = tmp_path / "h.csv"
    hp.save_csv(str(out))
    assert "01:00:00" in out.read_text(encoding="utf-8-sig")


def test_theme_language_and_on_top(window, app):
    ctx = window.ctx
    ctx.set("theme", "light")
    ctx.set("always_on_top", True)
    app.processEvents()
    ctx.set("language", "en")
    for _ in range(5):
        app.processEvents()
    new = app._temoprix_window
    assert new is not window
    assert new.pages[0].body.itemAt(0).widget().text() == "Time calculator"
    ctx.set("language", "pt")
    for _ in range(5):
        app.processEvents()
    assert app._temoprix_window.pages[0].body.itemAt(0).widget().text() == "Calculadora de tempo"


def test_translations_complete():
    import check_i18n
    from temoprix.ui.strings_en import EN
    assert [s for s in check_i18n.collect() if s not in EN] == []
