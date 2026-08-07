"""
Conteneur invisible pour gérer le cycle de vie de l'application (évite la fermeture)
"""
from PySide6.QtWidgets import QMainWindow, QMessageBox, QWidget, QApplication
from PySide6.QtCore import Qt


class ApplicationContainer(QMainWindow):
    """Fenêtre invisible qui garde l'application en vie."""
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setFixedSize(0, 0)
        self.hide()
        self.login_window = None
        self.main_window = None

    def show_login(self):
        from src.gui.login_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()

    def show_main_window(self):
        try:
            from src.gui.main_window import MainWindow
            self.main_window = MainWindow()
            self.main_window.show()
        except ImportError as e:
            # Fallback pour le développement
            try:
                from gui.main_window import MainWindow
                self.main_window = MainWindow()
                self.main_window.show()
            except ImportError:
                QMessageBox.critical(
                    self,
                    "Erreur",
                    f"Impossible d'ouvrir la fenetre principale.\n\nErreur: {e}"
                )