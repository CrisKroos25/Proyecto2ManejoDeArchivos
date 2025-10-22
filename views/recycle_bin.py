from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem
import os, json
from datetime import datetime
from functions.message import mostrar_mensaje
from functions.fat_manager import FATManagerHibrido
from functions.user_utils import verificar_usuario_actual

class PapeleraReciclaje(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ui/papelera.ui", self)

        self.btn_restore_file.clicked.connect(self.validar_permisos_para_restaurar)
        self.btn_delete_file.clicked.connect(self.validar_permisos_para_eliminar)
        self.load_data()

    def load_data(self):
        ruta = "data/fat_table.json"
        os.makedirs("data", exist_ok=True)

        # Si el archivo no existe, crear uno vacío
        if not os.path.exists(ruta):
            with open(ruta, "w", encoding="utf-8") as archivo:
                json.dump({}, archivo, indent=4, ensure_ascii=False)

        # Leer los metadatos
        with open(ruta, "r", encoding="utf-8") as archivo:
            self.metadatos = json.load(archivo)

        # Mostrar en tabla
        self.mostrar_en_tabla()

    def mostrar_en_tabla(self):
        # Filtrar solo los que están en la papelera
        en_papelera = {k: v for k, v in self.metadatos.items() if v.get("en_papelera", False)}

        self.table_widget.setRowCount(len(en_papelera))
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(["Nombre", "Ruta", "Fecha eliminación", "Propietario"])

        fila_visible = 0
        for nombre_archivo, datos in en_papelera.items():
            ruta = datos.get("ruta", "")
            fecha = datos.get("fecha_eliminacion", "")
            propietario = datos.get("propietario", "")

            if isinstance(fecha, (float, int)):
                fecha = datetime.fromtimestamp(fecha).strftime("%Y-%m-%d %H:%M:%S")

            self.table_widget.setItem(fila_visible, 0, QTableWidgetItem(nombre_archivo))
            self.table_widget.setItem(fila_visible, 1, QTableWidgetItem(ruta))
            self.table_widget.setItem(fila_visible, 2, QTableWidgetItem(str(fecha)))
            self.table_widget.setItem(fila_visible, 3, QTableWidgetItem(propietario))

            self.table_widget.setColumnWidth(0, 150)  # Nombre
            self.table_widget.setColumnWidth(1, 350)  # Ruta (más ancha)
            self.table_widget.setColumnWidth(2, 160)  # Fecha creación
            self.table_widget.setColumnWidth(3, 120)  # Propietario

            fila_visible += 1

    def validar_permisos_para_restaurar(self):
        usuario = verificar_usuario_actual()

        if not usuario:
            mostrar_mensaje("Error", "No hay un usuario activo actualmente.", "error")
            return

        if "escribir" in usuario.get("permisos", []):
            self.restaurar_archivo()
        else:
            mostrar_mensaje("Permiso denegado", "No tienes permisos para restaurar archivos.", "error")

    def validar_permisos_para_eliminar(self):
        usuario = verificar_usuario_actual()

        if not usuario:
            mostrar_mensaje("Error", "No hay un usuario activo actualmente.", "error")
            return

        if "escribir" in usuario.get("permisos", []):
            self.eliminar_archivo_definitivo()
        else:
            mostrar_mensaje("Permiso denegado", "No tienes permisos para eliminar archivos.", "error")


    def restaurar_archivo(self):
        fila = self.table_widget.currentRow()
        if fila == -1:
            mostrar_mensaje("Error", "Debe seleccionar un archivo primero.", "error")
            return

        nombre_archivo = self.table_widget.item(fila, 0).text()

        if not nombre_archivo:
            mostrar_mensaje("Error", "No se encontró la información del archivo.", "error")
            return

        fat = FATManagerHibrido()
        fat.restaurar_archivo(nombre_archivo)
        self.load_data()
        mostrar_mensaje("Éxito", f"Archivo '{nombre_archivo}' restaurado correctamente.", "info")


    def eliminar_archivo_definitivo(self):
        fila = self.table_widget.currentRow()
        if fila == -1:
            mostrar_mensaje("Error", "Debe seleccionar un archivo primero.", "error")
            return

        nombre_archivo = self.table_widget.item(fila, 0).text()

        if not nombre_archivo:
            mostrar_mensaje("Error", "No se encontró la información del archivo.", "error")
            return

        fat = FATManagerHibrido()
        fat.eliminar_definitivo(nombre_archivo)
        self.load_data()
        mostrar_mensaje("Éxito", f"Archivo '{nombre_archivo}' eliminado definitivamente.", "info")
