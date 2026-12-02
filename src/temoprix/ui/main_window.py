"""Main window: sidebar navigation + stacked tool pages + global shortcuts."""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QKeySequence, QPalette, QPixmap, QShortcut
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QFrame, QHBoxLayout,
                               QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
                               QPlainTextEdit, QStackedWidget, QTextEdit, QVBoxLayout, QWidget)

from .. import __version__, __website__
from .about import AboutDialog
from .context import AppContext
from .i18n import tr
from .pages import PAGES
from .resources import resource_path
from .theme import THEMES, stylesheet
from .widgets import button, copy_to_clipboard, label


class KeyFilter(QObject):
    """Enter = calculate, Esc = clear, Ctrl+C = copy main result (when nothing is selected)."""

    def __init__(self, window: "MainWindow"):
        super().__init__(window)
        self.win = window

    @staticmethod
    def _in_item_view(w) -> bool:
        while w is not None:
            if isinstance(w, QAbstractItemView):
                return True
            w = w.parentWidget()
        return False

    def eventFilter(self, obj, event):  # noqa: N802 - Qt API
        if event.type() != QEvent.KeyPress or not self.win.isActiveWindow():
            return False
        if QApplication.activePopupWidget() or QApplication.activeModalWidget():
            return False
        focus = QApplication.focusWidget()
        if focus is None or focus.window() is not self.win:
            return False
        key, mods = event.key(), event.modifiers()
        if self._in_item_view(focus) or isinstance(focus, (QPlainTextEdit, QTextEdit)):
            return False
        page = self.win.current_page()
        if key in (Qt.Key_Return, Qt.Key_Enter) and not (mods & ~Qt.KeypadModifier):
            if isinstance(focus, QComboBox) and focus.view().isVisible():
                return False
            QTimer.singleShot(0, page.on_enter)
            return True
        if key == Qt.Key_Escape and not mods:
            page.clear()
            return True
        if event.matches(QKeySequence.Copy):
            if isinstance(focus, QLineEdit) and focus.hasSelectedText():
                return False
            if isinstance(focus, QLabel) and focus.hasSelectedText():
                return False
            text = page.main_result()
            if text:
                copy_to_clipboard(text, self.win.ctx)
                return True
        return False


class MainWindow(QMainWindow):
    def __init__(self, ctx: AppContext):
        super().__init__()
        self.ctx = ctx
        self.setWindowTitle(f"Temoprix {__version__}")
        self.setWindowIcon(QIcon(str(resource_path("temoprix.ico"))))
        self.resize(1180, 820)
        self.setMinimumSize(760, 520)
        self._build()
        self._shortcuts()
        self.key_filter = KeyFilter(self)
        QApplication.instance().installEventFilter(self.key_filter)
        self.ctx.toast.connect(self._toast)
        self.ctx.settingsChanged.connect(self._settings_changed)
        self._applied = {k: ctx.get(k) for k in ("language", "theme", "ui_scale",
                                                 "always_on_top", "decimal_sep")}
        self.apply_theme()
        self.apply_on_top(ctx.get("always_on_top"), show=False)

    # ------------------------------------------------------------------
    def _build(self):
        central = QWidget()
        central.setObjectName("Central")
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        side = QFrame()
        side.setObjectName("SidebarFrame")
        side.setFixedWidth(250)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(12, 16, 12, 12)
        sl.setSpacing(8)
        brand = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(QPixmap(str(resource_path("temoprix.png"))).scaled(
            40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        brand.addWidget(logo)
        names = QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(label("Temoprix", "Brand"))
        names.addWidget(label(tr("calculadora de tempo") + f" · v{__version__}", "BrandVersion"))
        brand.addLayout(names, 1)
        sl.addLayout(brand)

        self.nav = QListWidget()
        self.nav.setObjectName("Sidebar")
        self.nav.setIconSize(QSize(18, 18))
        self.stack = QStackedWidget()
        self.pages = []
        for i, cls in enumerate(PAGES):
            page = cls(self.ctx)
            self.pages.append(page)
            self.stack.addWidget(page)
            item = QListWidgetItem(f"{cls.icon}   {tr(cls.title)}")
            if i < 9:
                item.setToolTip(f"Ctrl+{i + 1}")
            self.nav.addItem(item)
        self.nav.currentRowChanged.connect(self._go)
        sl.addWidget(self.nav, 1)

        self.btn_top = button("▲ " + tr("Sempre no topo"), lambda: self.toggle_on_top(),
                              "Ghost", "Ctrl+T")
        self.btn_top.setCheckable(True)
        self.btn_theme = button("◐ " + tr("Tema claro/escuro"), lambda: self.toggle_theme(),
                                "Ghost", "Ctrl+L")
        self.btn_about = button("ⓘ " + tr("Sobre"), lambda: self.about(), "Ghost", "F1")
        for b in (self.btn_top, self.btn_theme, self.btn_about):
            b.setStyleSheet("text-align: left;")
            sl.addWidget(b)
        credit = QLabel(f"CleitinhoDEV (<a href='{__website__}'>www.bugzinho.com</a>)")
        credit.setObjectName("Credit")
        credit.setOpenExternalLinks(True)
        credit.setAlignment(Qt.AlignCenter)
        sl.addWidget(credit)

        root.addWidget(side)
        root.addWidget(self.stack, 1)
        self.setCentralWidget(central)
        last = self.ctx.qs.value("last_page", 0)
        try:
            last = int(last)
        except (TypeError, ValueError):
            last = 0
        self.nav.setCurrentRow(last if 0 <= last < len(self.pages) else 0)
        self.statusBar().showMessage(tr("Dica: Enter calcula, Esc limpa, Ctrl+C copia o resultado."))

    def _shortcuts(self):
        for i in range(min(9, len(self.pages))):
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, lambda i=i: self.nav.setCurrentRow(i))
        QShortcut(QKeySequence("Ctrl+H"), self, lambda: self.goto("HistoryPage"))
        QShortcut(QKeySequence("Ctrl+T"), self, self.toggle_on_top)
        QShortcut(QKeySequence("Ctrl+L"), self, self.toggle_theme)
        QShortcut(QKeySequence("F1"), self, self.about)
        QShortcut(QKeySequence("Ctrl+Q"), self, self.close)

    def _toast(self, msg: str):
        self.statusBar().showMessage(msg, 4000)

    # ------------------------------------------------------------------
    def current_page(self):
        return self.stack.currentWidget()

    def goto(self, class_name: str):
        for i, p in enumerate(self.pages):
            if type(p).__name__ == class_name:
                self.nav.setCurrentRow(i)
                return p
        return None

    def _go(self, row: int):
        if row < 0:
            return
        self.stack.setCurrentIndex(row)
        self.ctx.qs.setValue("last_page", row)

    def about(self):
        AboutDialog(self).exec()

    def toggle_theme(self):
        self.ctx.set("theme", "light" if self.ctx.get("theme") == "dark" else "dark")

    def toggle_on_top(self):
        self.ctx.set("always_on_top", not self.ctx.get("always_on_top"))

    def apply_on_top(self, on: bool, show: bool = True):
        self.btn_top.setChecked(on)
        if bool(self.windowFlags() & Qt.WindowStaysOnTopHint) != on:
            self.setWindowFlag(Qt.WindowStaysOnTopHint, on)
            if show:
                self.show()

    def apply_theme(self):
        pal = THEMES.get(self.ctx.get("theme"), THEMES["dark"])
        app = QApplication.instance()
        qpal = app.palette()
        for role, color in ((QPalette.Link, pal.accent), (QPalette.LinkVisited, pal.accent),
                            (QPalette.Highlight, pal.accent),
                            (QPalette.HighlightedText, pal.accent_text),
                            (QPalette.Window, pal.bg), (QPalette.Base, pal.panel2),
                            (QPalette.Text, pal.text), (QPalette.WindowText, pal.text),
                            (QPalette.Button, pal.panel2), (QPalette.ButtonText, pal.text),
                            (QPalette.PlaceholderText, pal.muted)):
            qpal.setColor(role, QColor(color))
        app.setPalette(qpal)
        sheet = stylesheet(pal, self.ctx.get("ui_scale") / 100)
        if app.styleSheet() != sheet:  # re-polishing every widget is expensive
            app.setStyleSheet(sheet)

    def _settings_changed(self):
        now = {k: self.ctx.get(k) for k in self._applied}
        changed = {k for k in now if now[k] != self._applied[k]}
        self._applied = now
        if "theme" in changed or "ui_scale" in changed:
            self.apply_theme()
        if "always_on_top" in changed:
            self.apply_on_top(now["always_on_top"])
            self.ctx.toast.emit(tr("Sempre no topo: ligado") if now["always_on_top"]
                                else tr("Sempre no topo: desligado"))
        if "language" in changed or "decimal_sep" in changed:
            QTimer.singleShot(0, self.rebuild)

    def rebuild(self):
        """Recreate every page (used after a language change)."""
        row = self.nav.currentRow()
        QApplication.instance().removeEventFilter(self.key_filter)
        new = MainWindow(self.ctx)
        new.setGeometry(self.geometry())
        new.nav.setCurrentRow(row)
        if self.isMaximized():
            new.showMaximized()
        else:
            new.show()
        app = QApplication.instance()
        app._temoprix_window = new  # keep a reference
        self.ctx.settingsChanged.disconnect(self._settings_changed)
        self.ctx.toast.disconnect(self._toast)
        self.close()
        self.deleteLater()

    def closeEvent(self, event):  # noqa: N802
        self.ctx.qs.setValue("geometry", self.saveGeometry())
        super().closeEvent(event)
