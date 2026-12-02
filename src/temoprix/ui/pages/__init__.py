"""All tool pages, in sidebar order."""

from .age import AgePage
from .clock import ClockPage
from .converter import ConverterPage
from .dates import DatesPage
from .decimal_hours import DecimalHoursPage
from .duration import DurationPage
from .history import HistoryPage
from .settings import SettingsPage
from .stopwatch import StopwatchPage
from .timecode import TimecodePage
from .timesheet import TimesheetPage
from .timezones import TimezonePage

PAGES = [DurationPage, ConverterPage, DecimalHoursPage, DatesPage, AgePage, ClockPage,
         TimesheetPage, TimezonePage, TimecodePage, StopwatchPage, HistoryPage, SettingsPage]
