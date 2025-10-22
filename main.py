# main.py
import sys
from PyQt6.QtWidgets import QApplication
from views.home import Home
from functions.login import login

def main():
    app = QApplication(sys.argv)

    usuario = login()
    if not usuario:
        sys.exit(0)  # sale completamente si no se encontró

    # Solo crear la ventana si hay usuario válido
    w = Home()
    w.setMinimumWidth(520)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
