import sys

from PySide6.QtWidgets import QApplication

from sturm_app.config import load_config
from sturm_app.ui.main_window import MainWindow


def run_app() -> int:
    app = QApplication(sys.argv)
    window = MainWindow(load_config())
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(run_app())