"""
Point d'entrée principal
SIGB-CI
"""
import sys
import os

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PySide6.QtWidgets import QApplication, QMessageBox, QWizard
from PySide6.QtCore import Qt

from src.utils.first_run import first_run
from src.gui.setup_wizard import SetupWizard
from src.gui.login_window import LoginWindow
from src.gui.style import apply_global_app_style
from src.utils.app_container import ApplicationContainer


def main():
    app = QApplication(sys.argv)
    apply_global_app_style(app)
    
    # Créer le conteneur invisible
    container = ApplicationContainer()
    
    # Vérifier si c'est le premier lancement
    if first_run.is_first_run():
        # Lancer l'assistant de configuration
        wizard = SetupWizard()
        result = wizard.exec()
        
        if result == QWizard.accepted:
            # Configuration réussie, lancer la connexion
            container.show_login()
        else:
            # Configuration annulée ou échouée
            QMessageBox.critical(
                None,
                "Configuration requise",
                "La configuration initiale est obligatoire pour utiliser l'application.",
                QMessageBox.StandardButton.Ok
            )
            sys.exit(1)
    else:
        # Lancer directement la connexion
        container.show_login()
    
    # Lancer la boucle événementielle
    sys.exit(app.exec())


if __name__ == "__main__":
    main()