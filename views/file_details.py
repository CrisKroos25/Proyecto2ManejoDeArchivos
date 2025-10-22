from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow
from functions.fat_manager import FATManagerHibrido

class DetalleArchivo(QMainWindow):
    def __init__(self, nombre_archivo, datos_archivo: dict):
        super().__init__()
        uic.loadUi("ui/metadata.ui", self)

        self.setWindowTitle("Propiedades")
        self.resize(520, 600)  # tamaño inicial
        self.setMinimumSize(520, 600)  # tamaño mínimo
        self.setMaximumSize(1000, 600)  # límite superior opcional

        # Rellenar campos con los datos del archivo seleccionado
        self.lbl_nombre.setText(nombre_archivo)
        self.lbl_ruta.setText(datos_archivo.get("ruta", ""))
        self.lbl_papelera.setText("Sí" if datos_archivo.get("en_papelera", False) else "No")
        self.lbl_peso.setText(f"{datos_archivo.get('caracteres', 0)} caracteres")
        self.lbl_creacion.setText(datos_archivo.get("fecha_creacion", ""))
        self.lbl_modificacion.setText(str(datos_archivo.get("fecha_modificacion", "")))
        self.lbl_eliminacion.setText(str(datos_archivo.get("fecha_eliminacion", "")))
        self.lbl_propietario.setText(datos_archivo.get("propietario", ""))

        fat = FATManagerHibrido()
        contenido = fat.leer_archivo(nombre_archivo)

        self.text_edit.setPlainText(contenido)


