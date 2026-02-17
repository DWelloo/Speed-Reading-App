import sys
from PyQt6.QtWidgets import QApplication 
from view import MainWindow
from viewmodel import PlayerViewModel


def main():
    app = QApplication(sys.argv)
    vm = PlayerViewModel()
    window = MainWindow(vm)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
