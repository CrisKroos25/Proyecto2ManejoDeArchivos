from PyQt6.QtWidgets import QInputDialog, QLineEdit
import json
from functions.message import mostrar_mensaje

def login():
    # Solicitar usuario
    usuario, ok_usuario = QInputDialog.getText(
        None, "Iniciar sesión", "Ingrese su nombre de usuario:"
    )
    if not ok_usuario or not usuario.strip():
        return None

    # Cargar permisos
    try:
        with open("data/permisos.json", "r", encoding="utf-8") as archivo:
            permisos = json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        mostrar_mensaje("Error", "No se pudo acceder al archivo de permisos.", "error")
        return None

    # Buscar usuario y marcar como actual
    encontrado = False
    for registro in permisos:
        if usuario in registro:
            # Desactivar todos los usuarios actuales
            for r in permisos:
                r["actual"] = False
            # Marcar el usuario actual
            registro["actual"] = True
            encontrado = True
            break

    if not encontrado:
        mostrar_mensaje("Error", f"No se encontró el usuario '{usuario}'.", "error")
        return None

    # Solicitar contraseña (oculta)
    con, ok_con = QInputDialog.getText(
        None, "Iniciar sesión", "Ingrese su contraseña:",
        QLineEdit.EchoMode.Password  # 🔹 oculta el texto
    )
    if not ok_con or not con.strip():
        return None

    # Guardar cambios en permisos.json
    with open("data/permisos.json", "w", encoding="utf-8") as archivo:
        json.dump(permisos, archivo, indent=4, ensure_ascii=False)

    return usuario