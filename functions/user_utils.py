import json
import os

RUTA_PERMISOS = "data/permisos.json"

def verificar_usuario_actual():
    if not os.path.exists(RUTA_PERMISOS):
        return None

    with open(RUTA_PERMISOS, "r", encoding="utf-8") as archivo:
        permisos = json.load(archivo)

    for registro in permisos:
        for nombre, valor in registro.items():
            if nombre != "actual":  # Evitar comparar la clave "actual" como usuario
                if registro.get("actual", False) is True:
                    return {
                        "nombre": nombre,
                        "permisos": valor,
                        "es_actual": True
                    }
    return None  # Ningún usuario tiene actual=True

