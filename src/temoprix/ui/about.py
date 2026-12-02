"""About dialog."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from .. import __donate__, __repo__, __version__, __website__
from .i18n import tr
from .resources import resource_path


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Sobre o Temoprix"))
        self.setMinimumWidth(460)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        top = QHBoxLayout()
        icon = QLabel()
        pm = QPixmap(str(resource_path("temoprix.png")))
        icon.setPixmap(pm.scaled(96, 96, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        top.addWidget(icon)
        title = QLabel(f"<div style='font-size:26px;font-weight:700'>Temoprix</div>"
                       f"<div>{tr('Versão')} {__version__}</div>"
                       f"<div>{tr('A calculadora de tempo completa')}</div>")
        top.addWidget(title, 1)
        lay.addLayout(top)
        text = QLabel(
            f"<p>{tr('Feito com carinho por')} <b>CleitinhoDEV</b> "
            f"(<a href='{__website__}'>www.bugzinho.com</a>).</p>"
            f"<p>{tr('Gostou? Apoie o projeto:')} <a href='{__donate__}'>{__donate__}</a></p>"
            f"<p>{tr('Código-fonte')}: <a href='{__repo__}'>{__repo__}</a></p>"
            f"<p style='font-size:12px'>{tr('Software livre sob a licença GNU GPL versão 3 ou posterior. Sem qualquer garantia.')}</p>"
            f"<p style='font-size:12px'>{tr('Sucessor da Calculadora de Horas.')} "
            f"Python · PySide6 (Qt) · tzdata (IANA).</p>")
        text.setOpenExternalLinks(True)
        text.setWordWrap(True)
        text.setTextInteractionFlags(Qt.TextBrowserInteraction)
        lay.addWidget(text)
        ok = QPushButton("OK")
        ok.setObjectName("Primary")
        ok.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(ok)
        lay.addLayout(row)
