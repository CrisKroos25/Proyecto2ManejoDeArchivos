from PyQt6 import uic, QtGui
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem, QInputDialog
from functions.message import mostrar_mensaje
import os
import json


class Permisos(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ui/permisos.ui", self)
        self.permisos = []

        # Configurar columnas
        self.table_widget.setColumnCount(2)
        self.table_widget.setHorizontalHeaderLabels(["Nombre", "Permisos"])

        self.btn_add_user.clicked.connect(self.agregar_usuario)
        self.btn_delete_user.clicked.connect(self.eliminar_usuario)
        self.btn_edit_user.clicked.connect(self.editar_permisos)

        # Cargar los datos
        self.load_data()

    def load_data(self):
        ruta = "data/permisos.json"

        if os.path.exists(ruta):
            with open(ruta, "r", encoding="utf-8") as archivo:
                self.permisos = json.load(archivo)
        else:
            self.permisos = [
                {
                    "admin": ["leer", "escribir"],
                    "actual" : True
                }
            ]
            os.makedirs("data", exist_ok=True)
            with open(ruta, "w", encoding="utf-8") as archivo:
                json.dump(self.permisos, archivo, indent=4, ensure_ascii=False)

        # Mostrar los datos en la tabla
        self.table_widget.setRowCount(len(self.permisos))

        for fila, registro in enumerate(self.permisos):
            nombre = None
            permisos = []
            actual = False

            # Identificar las claves
            for clave, valor in registro.items():
                if isinstance(valor, list):
                    nombre = clave
                    permisos = valor
                elif clave == "actual":
                    actual = valor

            # Mostrar en tabla (puedes añadir una columna extra si lo deseas)
            self.table_widget.setItem(fila, 0, QTableWidgetItem(nombre))
            self.table_widget.setItem(fila, 1, QTableWidgetItem(", ".join(permisos)))

            # Ejemplo: marcar visualmente si es "actual"
            if actual:
                self.table_widget.item(fila, 0).setBackground(QtGui.QColor("#444"))  # verde suave

    def agregar_usuario(self):
        usuario, ok_usuario = QInputDialog.getText(self, "Agregar usuario", "Ingrese el nombre del nuevo usuario:")
        if not ok_usuario or not usuario:
            return

        lectura, ok_lectura = QInputDialog.getText(
            self, "Nuevo usuario", "Tendrá permisos de lectura (s/n): "
        )
        if not ok_lectura or lectura.lower() not in ("s", "n"):
            return

        escritura, ok_escritura = QInputDialog.getText(
            self, "Nuevo usuario", "Tendrá permisos de escritura (s/n): "
        )
        if not ok_escritura or escritura.lower() not in ("s", "n"):
            return

        permisos = []

        if lectura.lower() == "s":
            permisos.append("leer")

        if escritura.lower() == "s":
            permisos.append("escribir")

        nuevo_usuario = {
            usuario: permisos,
            "actual" : False
        }

        # Leer los existentes
        with open("data/permisos.json", "r", encoding="utf-8") as archivo:
            self.permisos = json.load(archivo)

        self.permisos.append(nuevo_usuario)

        # Guardar de nuevo
        with open("data/permisos.json", "w", encoding="utf-8") as archivo:
            json.dump(self.permisos, archivo, indent=4, ensure_ascii=False)

        self.load_data()
        mostrar_mensaje("Éxito", f"Usuario '{usuario}' agregado correctamente.", "info")

    def eliminar_usuario(self):
        usuario, ok_usuario = QInputDialog.getText(self, "Eliminar usuario", "Ingrese el nombre a eliminar:")
        if not ok_usuario or not usuario:
            return

        # Leer los existentes
        with open("data/permisos.json", "r", encoding="utf-8") as archivo:
            self.permisos = json.load(archivo)

        # Buscar si existe el usuario
        encontrado = False
        for registro in self.permisos:
            if usuario in registro:
                self.permisos.remove(registro)
                encontrado = True
                break

        if not encontrado:
            mostrar_mensaje("Error", f"No se encontró el usuario '{usuario}'.", "error")
            return

        # Guardar de nuevo sin el usuario eliminado
        with open("data/permisos.json", "w", encoding="utf-8") as archivo:
            json.dump(self.permisos, archivo, indent=4, ensure_ascii=False)

        self.load_data()
        mostrar_mensaje("Éxito", f"Usuario '{usuario}' eliminado correctamente.", "info")

    def editar_permisos(self):
        usuario, ok_usuario = QInputDialog.getText(self, "Editar permisos", "Ingrese el nombre del usuario:")
        if not ok_usuario or not usuario:
            return

        # Leer los existentes
        with open("data/permisos.json", "r", encoding="utf-8") as archivo:
            self.permisos = json.load(archivo)

        encontrado = False
        for i, registro in enumerate(self.permisos):
            if usuario in registro:
                lectura, ok_lectura = QInputDialog.getText(
                    self, "Editar usuario", "Tendrá permisos de lectura (s/n): "
                )
                if not ok_lectura or lectura.lower() not in ("s", "n"):
                    return

                escritura, ok_escritura = QInputDialog.getText(
                    self, "Editar usuario", "Tendrá permisos de escritura (s/n): "
                )
                if not ok_escritura or escritura.lower() not in ("s", "n"):
                    return

                permisos = []
                if lectura.lower() == "s":
                    permisos.append("leer")
                if escritura.lower() == "s":
                    permisos.append("escribir")

                # Reemplazar los permisos antiguos
                self.permisos[i] = {usuario: permisos}
                encontrado = True
                break

        if not encontrado:
            mostrar_mensaje("Error", f"No se encontró el usuario '{usuario}'.", "error")
            return

        # Guardar los cambios actualizados
        with open("data/permisos.json", "w", encoding="utf-8") as archivo:
            json.dump(self.permisos, archivo, indent=4, ensure_ascii=False)

        self.load_data()
        mostrar_mensaje("Éxito", f"Permisos del usuario '{usuario}' actualizados correctamente.", "info")






