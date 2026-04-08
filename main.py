from PySide6.QtWidgets import QApplication
import sys

from gui.dashboard import DashboardGUI
from models.app_state import AppState

if __name__ == "__main__":
    app = QApplication(sys.argv)

    state = AppState()
    window = DashboardGUI(state)

    window.show()

    sys.exit(app.exec())