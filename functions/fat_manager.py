import os
import json
from datetime import datetime
from functions.user_utils import verificar_usuario_actual

class FATManagerHibrido:
    def __init__(self, ruta_fat="data/fat_table.json", carpeta_bloques="data/blocks", carpeta_archivos="data/archivos"):
        self.ruta_fat = ruta_fat
        self.carpeta_archivos = carpeta_archivos
        self.carpeta_bloques = carpeta_bloques
        os.makedirs(self.carpeta_archivos, exist_ok=True)
        os.makedirs(self.carpeta_bloques, exist_ok=True)
        self.fat_data = self.load_fat()

    # ------------------------------------------------------------
    def load_fat(self):
        if not os.path.exists(self.ruta_fat):
            with open(self.ruta_fat, "w", encoding="utf-8") as f:
                json.dump({}, f, indent=4, ensure_ascii=False)
            return {}
        with open(self.ruta_fat, "r", encoding="utf-8") as f:
            return json.load(f)

    # ------------------------------------------------------------
    def guardar_fat(self):
        with open(self.ruta_fat, "w", encoding="utf-8") as f:
            json.dump(self.fat_data, f, indent=4, ensure_ascii=False)

    # ------------------------------------------------------------
    def generar_nombre_bloque(self):
        existentes = os.listdir(self.carpeta_bloques)
        if not existentes:
            return "block_001.json"
        numeros = [
            int(f.split("_")[1].split(".")[0])
            for f in existentes if f.startswith("block_")
        ]
        nuevo_id = max(numeros) + 1
        return f"block_{nuevo_id:03d}.json"

    # ------------------------------------------------------------
    def crear_archivo(self, nombre_archivo):
        # Crear archivo físico vacío
        ruta_fisica = self._crear_archivo_vacio(nombre_archivo)

        # Crear bloque inicial (vacío)
        primer_bloque = self._crear_bloque_inicial()

        # Crear metadata lógica
        metadata = self._crear_metadata(nombre_archivo, ruta_fisica, primer_bloque)

        # Registrar en FAT global
        self.registrar_en_fat(nombre_archivo, metadata)

    def _crear_archivo_vacio(self, nombre):
        # Crear la ruta completa dentro de data/archivos/
        ruta_archivo = os.path.join(self.carpeta_archivos, nombre)

        # Crear archivo vacío
        with open(ruta_archivo, "w", encoding="utf-8") as f:
            f.write("")

        return os.path.abspath(ruta_archivo)

    def _crear_bloque_inicial(self):
        bloque = self.generar_nombre_bloque()
        ruta_bloque = os.path.join(self.carpeta_bloques, bloque)
        with open(ruta_bloque, "w", encoding="utf-8") as f:
            json.dump({"datos": "", "siguiente": None, "eof": True}, f, indent=4)
        return bloque

    def _crear_metadata(self, nombre, ruta, bloque):
        usuario = verificar_usuario_actual()
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return {
            "ruta": ruta,
            "en_papelera": False,
            "caracteres": 0,
            "fecha_creacion": fecha,
            "fecha_modificacion": None,
            "fecha_eliminacion": None,
            "propietario": usuario["nombre"],
            "permisos": {
                "lectura": "leer" in usuario.get("permisos", []),
                "escritura": "escribir" in usuario.get("permisos", [])
            },
            "inicio": bloque
        }

    def registrar_en_fat(self, nombre, metadata):
        self.fat_data[nombre] = metadata
        self.guardar_fat()

    # ------------------------------------------------------------
    def modificar_archivo(self, nombre_archivo, nuevo_contenido):
        """
        Reemplaza el contenido completo de un archivo:
        - Borra los bloques antiguos.
        - Crea nuevos bloques con el nuevo contenido.
        - Actualiza la FAT.
        """

        # Verificar existencia en la FAT
        self._verificar_existencia(nombre_archivo)

        # Eliminar bloques anteriores
        self._eliminar_bloques_antiguos(nombre_archivo)

        # Crear nuevos bloques
        primer_bloque = self._crear_bloques_desde_contenido(nuevo_contenido)

        # Actualizar fecha de modificacion
        self._actualizar_fecha_modificacion(nombre_archivo)

        # Actualizar total de caracteres
        self._actualizar_no_caracteres(nombre_archivo, nuevo_contenido)

        # Actualizar contenido en el archivo fisico
        self._actualizar_fisico(nombre_archivo, nuevo_contenido)

        # Actualizar FAT
        self._actualizar_fat(nombre_archivo, primer_bloque)

        return primer_bloque

    def _verificar_existencia(self, nombre_archivo):
        ruta = os.path.join(self.carpeta_archivos, nombre_archivo)
        if nombre_archivo not in self.fat_data or os.path.exists(ruta) is False:
            raise FileNotFoundError(f"El archivo '{nombre_archivo}' no existe en la FAT.")

    def _eliminar_bloques_antiguos(self, nombre_archivo):
        bloque_actual = self.fat_data[nombre_archivo]["inicio"]
        bloques_a_eliminar = []

        while bloque_actual:
            ruta_bloque = os.path.join(self.carpeta_bloques, bloque_actual)
            if not os.path.exists(ruta_bloque):
                break
            with open(ruta_bloque, "r", encoding="utf-8") as f:
                bloque = json.load(f)
            bloques_a_eliminar.append(ruta_bloque)
            bloque_actual = bloque.get("siguiente")

        for ruta in bloques_a_eliminar:
            os.remove(ruta)

    def _crear_bloques_desde_contenido(self, contenido):
        bloques = [contenido[i:i + 20] for i in range(0, len(contenido), 20)]
        if not bloques:
            bloques = [""]

        bloque_anterior = None
        primer_bloque = None

        for i, datos in enumerate(bloques):
            nombre_bloque = self.generar_nombre_bloque()
            ruta_bloque = os.path.join(self.carpeta_bloques, nombre_bloque)

            bloque_data = {
                "datos": datos,
                "siguiente": None,
                "eof": False
            }

            # Enlazar con el bloque anterior
            if bloque_anterior:
                ruta_anterior = os.path.join(self.carpeta_bloques, bloque_anterior)
                with open(ruta_anterior, "r+", encoding="utf-8") as f:
                    prev_data = json.load(f)
                    prev_data["siguiente"] = nombre_bloque
                    f.seek(0)
                    json.dump(prev_data, f, indent=4, ensure_ascii=False)
                    f.truncate()

            # Marcar fin de archivo
            if i == len(bloques) - 1:
                bloque_data["eof"] = True

            # Guardar bloque actual
            with open(ruta_bloque, "w", encoding="utf-8") as f:
                json.dump(bloque_data, f, indent=4, ensure_ascii=False)

            if primer_bloque is None:
                primer_bloque = nombre_bloque

            bloque_anterior = nombre_bloque

        return primer_bloque

    def _actualizar_fecha_modificacion(self, nombre_archivo):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.fat_data[nombre_archivo]["fecha_modificacion"] = fecha

    def _actualizar_no_caracteres(self, nombre_archivo, contenido):
        self.fat_data[nombre_archivo]["caracteres"] = len(contenido)

    def _actualizar_fisico(self, nombre_archivo, contenido):
        ruta_archivo = os.path.join(self.carpeta_archivos, nombre_archivo)

        # Modificar archivo
        with open(ruta_archivo, "w", encoding="utf-8") as f:
            f.write(contenido)

    def _actualizar_fat(self, nombre_archivo, primer_bloque):
        self.fat_data[nombre_archivo]["inicio"] = primer_bloque
        self.guardar_fat()

    # ------------------------------------------------------------

    def leer_archivo(self, nombre_archivo):
        """Reconstruye el contenido del archivo a partir de los bloques."""
        if nombre_archivo not in self.fat_data:
            raise FileNotFoundError(f"El archivo '{nombre_archivo}' no existe en la FAT.")

        bloque_actual = self.fat_data[nombre_archivo]["inicio"]
        contenido = ""

        while bloque_actual:
            ruta_bloque = os.path.join(self.carpeta_bloques, bloque_actual)
            with open(ruta_bloque, "r", encoding="utf-8") as f:
                bloque = json.load(f)
            contenido += bloque["datos"]
            bloque_actual = bloque["siguiente"]

        return contenido

    # ------------------------------------------------------------

    def eliminar_archivo(self, nombre_archivo):
        """
        Elimina completamente un archivo:
        - Verifica su existencia en la FAT.
        - Elimina los bloques asociados.
        - Elimina el archivo físico en data/archivos.
        - Elimina la entrada en la FAT.
        """

        # Verificar que exista en la FAT
        self._verificar_existencia(nombre_archivo)

        # Eliminar los bloques físicos asociados
        #self._eliminar_bloques_antiguos(nombre_archivo)

        # Eliminar el archivo físico del directorio data/archivos
        #self._eliminar_archivo_fisico(nombre_archivo)

        # Eliminar la entrada de la FAT
        #._eliminar_de_fat(nombre_archivo)

        # Actualizar estado booleano en papeleara
        self.actualizar_valor_en_papelera(nombre_archivo)

        # Guardar cambios
        self.guardar_fat()

    def actualizar_valor_en_papelera(self, nombre_archivo):
        if nombre_archivo in self.fat_data:
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            self.fat_data[nombre_archivo]["en_papelera"] = True
            self.fat_data[nombre_archivo]["fecha_eliminacion"] = fecha

    def _eliminar_archivo_fisico(self, nombre_archivo):
        ruta_archivo = os.path.join(self.carpeta_archivos, nombre_archivo)
        if os.path.exists(ruta_archivo):
            os.remove(ruta_archivo)
        else:
            raise FileNotFoundError(f"Archivo físico no encontrado: {ruta_archivo}")

    def _eliminar_de_fat(self, nombre_archivo):
        if nombre_archivo in self.fat_data:
            del self.fat_data[nombre_archivo]
        else:
            raise FileNotFoundError(f"El archivo '{nombre_archivo}' no estaba en la FAT.")

    # ------------------------------------------------------------

    def restaurar_archivo(self, nombre_archivo):
        # Verificar que exista en la FAT
        self._verificar_existencia(nombre_archivo)

        # Actualizar estado booleano en papeleara
        self.actualizar_valor_en_archivos(nombre_archivo)

        # Guardar cambios
        self.guardar_fat()

    def actualizar_valor_en_archivos(self, nombre_archivo):
        self.fat_data[nombre_archivo]["en_papelera"] = False

    # ------------------------------------------------------------

    def eliminar_definitivo(self, nombre_archivo):
        """
        Elimina completamente un archivo:
        - Verifica su existencia en la FAT.
        - Elimina los bloques asociados.
        - Elimina el archivo físico en data/archivos.
        - Elimina la entrada en la FAT.
        """

        # Verificar que exista en la FAT
        self._verificar_existencia(nombre_archivo)

        # Eliminar los bloques físicos asociados
        self._eliminar_bloques_antiguos(nombre_archivo)

        # Eliminar el archivo físico del directorio data/archivos
        self._eliminar_archivo_fisico(nombre_archivo)

        # Eliminar la entrada de la FAT
        self._eliminar_de_fat(nombre_archivo)

        # Guardar cambios
        self.guardar_fat()





