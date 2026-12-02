"""Shared application state: settings, history and formatting helpers."""

from __future__ import annotations

from fractions import Fraction

from PySide6.QtCore import QObject, QSettings, Signal

from ..core.duration import Duration
from ..core.formatting import format_clock, format_compact, format_number, format_verbose
from ..core.history import History
from ..core.units import YearMode
from . import i18n


class AppContext(QObject):
    settingsChanged = Signal()
    historyChanged = Signal()
    toast = Signal(str)

    DEFAULTS = {
        "language": "pt",
        "theme": "dark",
        "year_mode": YearMode.GREGORIAN.value,
        "decimal_sep": ",",
        "decimals": 6,
        "always_on_top": False,
        "save_history": True,
        "ui_scale": 100,
        "show_days_in_clock": False,
        "twelve_hour": False,
    }

    def __init__(self, settings: QSettings | None = None):
        super().__init__()
        self.qs = settings or QSettings("CleitinhoDEV", "Temoprix")
        self.history = History()
        if self.get("save_history"):
            self.history.load_json(self.qs.value("history", "[]"))
        i18n.set_language(self.get("language"))

    # -- settings ---------------------------------------------------------
    def get(self, key: str):
        default = self.DEFAULTS[key]
        value = self.qs.value(key, default)
        if isinstance(default, bool):
            return value in (True, "true", "True", 1, "1")
        if isinstance(default, int):
            try:
                return int(value)
            except (TypeError, ValueError):
                return default
        return value

    def set(self, key: str, value) -> None:
        self.qs.setValue(key, value)
        if key == "language":
            i18n.set_language(value)
        self.settingsChanged.emit()

    @property
    def lang(self) -> str:
        return i18n.language()

    @property
    def year_mode(self) -> YearMode:
        try:
            return YearMode(self.get("year_mode"))
        except ValueError:
            return YearMode.GREGORIAN

    @property
    def sep(self) -> str:
        return "." if self.get("decimal_sep") == "." else ","

    # -- formatting -------------------------------------------------------
    def num(self, value, decimals: int | None = None, approx: bool = True) -> str:
        return format_number(Fraction(value), decimals=self.get("decimals") if decimals is None
                             else decimals, decimal_sep=self.sep, approx_mark=approx)

    def clock(self, d: Duration, frac_digits: int | None = None, show_days: bool | None = None) -> str:
        return format_clock(d, frac_digits=frac_digits, decimal_sep=self.sep,
                            show_days=self.get("show_days_in_clock") if show_days is None
                            else show_days)

    def verbose(self, d: Duration, keys=None) -> str:
        kwargs = {"lang": self.lang, "mode": self.year_mode, "decimal_sep": self.sep}
        if keys:
            kwargs["keys"] = keys
        return format_verbose(d, **kwargs)

    def compact(self, d: Duration) -> str:
        return format_compact(d, mode=self.year_mode, decimal_sep=self.sep)

    # -- history ----------------------------------------------------------
    def add_history(self, tool: str, expression: str, result: str) -> None:
        self.history.add(tool, expression, result)
        self._save_history()
        self.historyChanged.emit()

    def clear_history(self) -> None:
        self.history.clear()
        self._save_history()
        self.historyChanged.emit()

    def _save_history(self) -> None:
        if self.get("save_history"):
            self.qs.setValue("history", self.history.to_json())
        else:
            self.qs.remove("history")
