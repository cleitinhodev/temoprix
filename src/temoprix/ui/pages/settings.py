"""Preferences (persisted with QSettings)."""

from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QComboBox, QSpinBox

from ..i18n import tr
from ..widgets import Card, Page, button, grid, hbox, label
from .converter import year_mode_combo


class SettingsPage(Page):
    title = "Configurações"
    subtitle = "Aparência, idioma e convenções de cálculo. Tudo é salvo automaticamente."
    icon = "⚙"

    def build(self):
        ctx = self.ctx
        look = Card(tr("Aparência"))
        self.theme = QComboBox()
        self.theme.addItem(tr("Escuro (clássico)"), "dark")
        self.theme.addItem(tr("Claro"), "light")
        self.theme.setCurrentIndex(max(0, self.theme.findData(ctx.get("theme"))))
        self.theme.currentIndexChanged.connect(lambda _i: ctx.set("theme", self.theme.currentData()))
        self.lang = QComboBox()
        self.lang.addItem("Português (Brasil)", "pt")
        self.lang.addItem("English", "en")
        self.lang.setCurrentIndex(max(0, self.lang.findData(ctx.get("language"))))
        self.lang.currentIndexChanged.connect(
            lambda _i: ctx.set("language", self.lang.currentData()))
        self.scale = QSpinBox()
        self.scale.setRange(80, 200)
        self.scale.setSingleStep(10)
        self.scale.setSuffix(" %")
        self.scale.setValue(ctx.get("ui_scale"))
        self.scale.valueChanged.connect(lambda v: ctx.set("ui_scale", v))
        self.on_top = QCheckBox(tr("Manter a janela sempre no topo"))
        self.on_top.setChecked(ctx.get("always_on_top"))
        self.on_top.toggled.connect(lambda v: ctx.set("always_on_top", v))
        look.add(grid([[tr("Tema"), self.theme], [tr("Idioma"), self.lang],
                       [tr("Tamanho do texto"), self.scale]]))
        look.add(self.on_top)
        self.add(look)

        calc = Card(tr("Cálculo e exibição"))
        self.mode = year_mode_combo(ctx)
        self.sep = QComboBox()
        self.sep.addItem(tr("Vírgula (1,5)"), ",")
        self.sep.addItem(tr("Ponto (1.5)"), ".")
        self.sep.setCurrentIndex(max(0, self.sep.findData(ctx.get("decimal_sep"))))
        self.sep.currentIndexChanged.connect(lambda _i: ctx.set("decimal_sep", self.sep.currentData()))
        self.dec = QSpinBox()
        self.dec.setRange(0, 15)
        self.dec.setValue(ctx.get("decimals"))
        self.dec.valueChanged.connect(lambda v: ctx.set("decimals", v))
        self.days = QCheckBox(tr("Mostrar dias no formato de relógio (1d 02:00:00 em vez de 26:00:00)"))
        self.days.setChecked(ctx.get("show_days_in_clock"))
        self.days.toggled.connect(lambda v: ctx.set("show_days_in_clock", v))
        self.h12 = QCheckBox(tr("Horários em 12 horas (AM/PM)"))
        self.h12.setChecked(ctx.get("twelve_hour"))
        self.h12.toggled.connect(lambda v: ctx.set("twelve_hour", v))
        self.hist = QCheckBox(tr("Guardar o histórico entre sessões"))
        self.hist.setChecked(ctx.get("save_history"))
        self.hist.toggled.connect(self._hist)
        calc.add(grid([[tr("Mês e ano valem"), self.mode], [tr("Separador decimal"), self.sep],
                       [tr("Casas decimais máximas"), self.dec]]))
        calc.add(self.days)
        calc.add(self.h12)
        calc.add(self.hist)
        calc.add(label(tr(
            "Sobre meses e anos: nas calculadoras de duração e no conversor, 1 mês = 1/12 do ano "
            "escolhido acima (no padrão gregoriano, 30,436875 dias). Na página Datas os meses e "
            "anos são sempre os do calendário real (31/01 + 1 mês = 28 ou 29/02)."), "Hint", wrap=True))
        self.add(calc)

        keys = Card(tr("Atalhos de teclado"))
        rows = [("Enter", tr("Calcular / adicionar à lista")), ("Esc", tr("Limpar a página")),
                ("Ctrl+C", tr("Copiar o resultado principal (sem texto selecionado)")),
                ("Ctrl+1 … Ctrl+9", tr("Ir para a ferramenta")), ("Ctrl+H", tr("Histórico")),
                ("Ctrl+T", tr("Sempre no topo")), ("Ctrl+L", tr("Alternar tema claro/escuro")),
                ("F1", tr("Sobre o Temoprix"))]
        keys.add(grid([[label(k, "Mono"), label(v, "Muted")] for k, v in rows]))
        self.add(keys)
        self.add(hbox(button(tr("Restaurar padrões"), self.reset_defaults, "Danger"), None))

    def _hist(self, v: bool):
        self.ctx.set("save_history", v)
        self.ctx._save_history()

    def reset_defaults(self):
        for k, v in self.ctx.DEFAULTS.items():
            if k != "language":
                self.ctx.qs.setValue(k, v)
        self.ctx.set("language", self.ctx.DEFAULTS["language"])
