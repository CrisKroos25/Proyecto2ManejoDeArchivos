from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget
)
from PyQt6.QtCore import Qt

from views.permissions import Permisos
from views.file_explorer import ExploradorArchivos
from views.recycle_bin import PapeleraReciclaje
from functions.message import mostrar_mensaje
from functions.user_utils import verificar_usuario_actual


class Home(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Panel Principal")
        self.setGeometry(200, 100, 900, 600)

        # ---------- CONTENEDOR PRINCIPAL ----------
        central = QWidget()
        self.setCentralWidget(central)

        layout_principal = QVBoxLayout(central)

        # ---------- PANEL SUPERIOR DE BOTONES ----------
        barra_botones = QHBoxLayout()

        self.btn_permisos = QPushButton("🛡️")
        self.btn_explorador_archivos = QPushButton("🗂️")
        self.btn_papalera = QPushButton("🗑️")

        for btn in (self.btn_permisos, self.btn_explorador_archivos, self.btn_papalera):
            btn.setFixedHeight(40)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

        barra_botones.addWidget(self.btn_permisos)
        barra_botones.addWidget(self.btn_explorador_archivos)
        barra_botones.addWidget(self.btn_papalera)
        barra_botones.addStretch()

        # ---------- STACK DE CONTENIDOS ----------
        self.stack = QStackedWidget()

        # Página 0: Permisos
        self.pagina_permisos = Permisos()

        # Página 1: Explorador de Archivos
        self.pagina_explorador = ExploradorArchivos()

        # Página 2: Explorador de Archivos
        self.pagina_papelera = PapeleraReciclaje()

        # Agregar al stack
        self.stack.addWidget(self.pagina_permisos)
        self.stack.addWidget(self.pagina_explorador)
        self.stack.addWidget(self.pagina_papelera)

        # ---------- Agregar al layout principal ----------
        layout_principal.addLayout(barra_botones)
        layout_principal.addWidget(self.stack)

        # ---------- Conexiones ----------
        self.btn_permisos.clicked.connect(self.mostrar_permisos)
        self.btn_explorador_archivos.clicked.connect(self.mostrar_explorador)
        self.btn_papalera.clicked.connect(self.mostrar_papelera)

        # Página inicial
        self.stack.setCurrentIndex(1)

    # Métodos de cambio de vista
    def mostrar_permisos(self):
        usuario = verificar_usuario_actual()
        if usuario and usuario["nombre"] == "admin" and usuario["es_actual"]:
            self.stack.setCurrentWidget(self.pagina_permisos)
        else:
            mostrar_mensaje("Error", "Tu usuario no tiene permisos para acceder.", "error")

    def mostrar_explorador(self):
        self.pagina_explorador.load_data()
        self.stack.setCurrentWidget(self.pagina_explorador)

    def mostrar_papelera(self):
        self.pagina_papelera.load_data()
        self.stack.setCurrentWidget(self.pagina_papelera)

