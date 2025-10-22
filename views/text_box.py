from PyQt6 import uic
from PyQt6.QtWidgets import QDialog
from functions.fat_manager import FATManagerHibrido

class CuadroTexto(QDialog):
    def __init__(self, nombre_archivo):
        super().__init__()
        uic.loadUi("ui/cuadro_de_texto.ui", self)

        self.setWindowTitle("Editar contenido")
        self.setFixedSize(310, 390)
        self.texto_resultado = None

        self.btn_ok.clicked.connect(self.guardar_texto)
        self.btn_cancel.clicked.connect(self.cancelar)

        fat = FATManagerHibrido()
        contenido = fat.leer_archivo(nombre_archivo)
        self.text_edit.setPlainText(contenido)

    def guardar_texto(self):
        self.texto_resultado = self.text_edit.toPlainText()
        self.accept()  # Cierra el diálogo con "OK"

    def cancelar(self):
        self.texto_resultado = None
        self.reject()  # Cierra el diálogo con "Cancelar"
