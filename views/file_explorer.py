import os, json
from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow, QInputDialog, QTableWidgetItem
from datetime import datetime
from views.file_details import DetalleArchivo
from views.text_box import CuadroTexto
from functions.message import mostrar_mensaje
from functions.user_utils import verificar_usuario_actual
from functions.fat_manager import FATManagerHibrido


class ExploradorArchivos(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ui/file_explorer.ui", self)

        # Estructura principal de metadatos
        self.metadatos = []

        # Conectar botones
        self.btn_add_file.clicked.connect(self.validar_permisos_para_crear)
        self.btn_open_file.clicked.connect(self.validar_permisos_para_abrir)
        self.btn_edit_file.clicked.connect(self.validar_permisos_para_modificar)
        self.btn_delete_file.clicked.connect(self.validar_permisos_para_eliminar)

        # Cargar los datos existentes al iniciar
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
        # Filtrar los archivos activos (no en papelera)
        activos = {k: v for k, v in self.metadatos.items() if not v.get("en_papelera", False)}

        self.table_widget.setRowCount(len(activos))
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(["Nombre", "Ruta", "Fecha creación", "Propietario"])

        fila_visible = 0
        for nombre_archivo, datos in activos.items():
            ruta = datos.get("ruta", "")
            fecha = datos.get("fecha_creacion", "")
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

    def validar_permisos_para_crear(self):
        usuario = verificar_usuario_actual()

        if not usuario:
            mostrar_mensaje("Error", "No hay un usuario activo actualmente.", "error")
            return

        if "escribir" in usuario.get("permisos", []):
            self.crear_archivo()
        else:
            mostrar_mensaje("Permiso denegado", "No tienes permisos para crear archivos.", "error")

    def validar_permisos_para_modificar(self):
        usuario = verificar_usuario_actual()

        if not usuario:
            mostrar_mensaje("Error", "No hay un usuario activo actualmente.", "error")
            return

        if "escribir" in usuario.get("permisos", []):
            self.modificar_archivo()
        else:
            mostrar_mensaje("Permiso denegado", "No tienes permisos para modificar archivos.", "error")

    def validar_permisos_para_abrir(self):
        usuario = verificar_usuario_actual()

        if not usuario:
            mostrar_mensaje("Error", "No hay un usuario activo actualmente.", "error")
            return

        if "leer" in usuario.get("permisos", []):
            self.abrir_archivo()
        else:
            mostrar_mensaje("Permiso denegado", "No tienes permisos para leer archivos.", "error")

    def validar_permisos_para_eliminar(self):
        usuario = verificar_usuario_actual()

        if not usuario:
            mostrar_mensaje("Error", "No hay un usuario activo actualmente.", "error")
            return

        if "escribir" in usuario.get("permisos", []):
            self.eliminar_archivo()
        else:
            mostrar_mensaje("Permiso denegado", "No tienes permisos para eliminar archivos.", "error")

    def crear_archivo(self):
        nombre, ok_nombre = QInputDialog.getText(self, "Crear archivo", "Ingrese el nombre del nuevo archivo:")
        if not ok_nombre or not nombre.strip():
            return

        nombre_archivo = f"{nombre}.txt"

        # Crear archivo y guardarlo en la FAT
        fat = FATManagerHibrido()
        fat.crear_archivo(nombre_archivo)

        # Actualizar tabla visual
        self.load_data()

        # Mensaje visual
        mostrar_mensaje("Éxito", f"Archivo '{nombre_archivo}'.txt creado correctamente.", "info")

    def abrir_archivo(self):
        # Obtener fila seleccionada
        fila = self.table_widget.currentRow()
        if fila == -1:
            mostrar_mensaje("Error", "Debe seleccionar un archivo primero.", "error")
            return

        # Obtener el nombre del archivo desde la tabla
        nombre = self.table_widget.item(fila, 0).text()

        # Buscar ese archivo en el JSON (self.metadatos)
        nombre_archivo = None
        metadata_archivo = None
        for nombre_archivo, metadata in self.metadatos.items():
            if nombre == nombre_archivo:
                nombre_archivo, metadata_archivo = nombre_archivo, metadata
                break

        if not nombre_archivo:
            mostrar_mensaje("Error", "No se encontró la información del archivo.", "error")
            return

        # Abrir nueva ventana con detalles
        self.detalle = DetalleArchivo(nombre_archivo, metadata_archivo)
        self.detalle.show()

    def modificar_archivo(self):
        fila = self.table_widget.currentRow()
        if fila == -1:
            mostrar_mensaje("Error", "Debe seleccionar un archivo primero.", "error")
            return

        nombre_archivo = self.table_widget.item(fila, 0).text()

        self.ventana_texto = CuadroTexto(nombre_archivo)
        resultado = self.ventana_texto.exec()  # bloquea hasta cerrar

        if resultado == 0 or not self.ventana_texto.texto_resultado:
            mostrar_mensaje("Cancelado", "No se realizó ninguna modificación.", "warning")
            return

        texto_nuevo = self.ventana_texto.texto_resultado
        fat = FATManagerHibrido()
        fat.modificar_archivo(nombre_archivo, texto_nuevo)
        mostrar_mensaje("Éxito", f"Archivo '{nombre_archivo}' modificado correctamente.", "info")

        self.load_data()

    def eliminar_archivo(self):
        fila = self.table_widget.currentRow()
        if fila == -1:
            mostrar_mensaje("Error", "Debe seleccionar un archivo primero.", "error")
            return

        nombre_archivo = self.table_widget.item(fila, 0).text()

        if not nombre_archivo:
            mostrar_mensaje("Error", "No se encontró la información del archivo.", "error")
            return

        confirmacion, ok_confirmacion = QInputDialog.getText(
            self, "Confirmar eliminación", "¿Desea eliminar este archivo? (s/n): "
        )
        if not ok_confirmacion or confirmacion.lower() not in ("s", "n"):
            return

        if confirmacion.lower() == "s":
            fat = FATManagerHibrido()
            fat.eliminar_archivo(nombre_archivo)
            mostrar_mensaje("Éxito", f"Archivo '{nombre_archivo}' eliminado correctamente.", "info")
            self.table_widget.clearContents()
            self.load_data()

        else:
            mostrar_mensaje("Cancelado", "No se realizó ninguna eliminación.", "warning")

