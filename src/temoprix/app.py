"""Application bootstrap."""

from __future__ import annotations

import sys


def _selftest(app, win) -> int:
    """Run every page once (used by CI on the packaged .exe: ``Temoprix.exe --selftest``)."""
    from datetime import datetime

    from .core import timezones
    try:
        for i, page in enumerate(win.pages):
            win.nav.setCurrentRow(i)
            app.processEvents()
            page.calculate()
        src, dst = timezones.convert(datetime(2026, 1, 1, 12), "America/Sao_Paulo", "Asia/Tokyo")
        assert dst.local.hour == 0, dst
        assert len(timezones.all_zones()) > 300
        return 0
    except Exception:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        return 1


def main(argv: list[str] | None = None) -> int:
    from PySide6.QtCore import QSettings, Qt, QTimer
    from PySide6.QtGui import QGuiApplication, QIcon
    from PySide6.QtWidgets import QApplication

    from . import __app_name__, __version__
    from .ui.context import AppContext
    from .ui.main_window import MainWindow
    from .ui.resources import resource_path

    if sys.platform == "win32":
        try:  # own taskbar icon instead of python.exe's
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CleitinhoDEV.Temoprix")
        except Exception:  # noqa: BLE001
            pass
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv if argv is None else list(argv))
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version__)
    app.setOrganizationName("CleitinhoDEV")
    app.setWindowIcon(QIcon(str(resource_path("temoprix.ico"))))
    app.setStyle("Fusion")
    args = sys.argv if argv is None else argv
    selftest = "--selftest" in args
    if selftest:
        import tempfile
        from pathlib import Path
        ini = Path(tempfile.mkdtemp()) / "selftest.ini"
        ctx = AppContext(QSettings(str(ini), QSettings.IniFormat))
    else:
        ctx = AppContext()
    win = MainWindow(ctx)
    geo = ctx.qs.value("geometry")
    if geo is not None:
        win.restoreGeometry(geo)
    win.show()
    app._temoprix_window = win
    if selftest:
        result = {"code": 1}

        def run():
            result["code"] = _selftest(app, win)
            app.quit()

        QTimer.singleShot(300, run)
        app.exec()
        print("selftest", "OK" if result["code"] == 0 else "FAILED")
        return result["code"]
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
