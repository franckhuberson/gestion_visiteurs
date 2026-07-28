from PySide6.QtWidgets import QApplication


def get_global_app_stylesheet() -> str:
    return """
        QWidget {
            font-family: 'Segoe UI', Inter, sans-serif;
        }
        
        /* === STYLE POUR LES QMESSAGEBOX === */
        QMessageBox {
            background-color: #FFFFFF;
            border: 2px solid #E5E7EB;
            border-radius: 16px;
            min-width: 400px;
            padding: 16px;
        }
        QMessageBox QLabel {
            color: #111827;
            background-color: #FFFFFF;
            font-family: 'Segoe UI', Inter, sans-serif;
            font-size: 14px;
            padding: 8px 0;
        }
        QMessageBox QPushButton {
            background-color: #2563EB;
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 28px;
            font-weight: 600;
            font-size: 14px;
            min-height: 38px;
            min-width: 100px;
            font-family: 'Segoe UI', Inter, sans-serif;
            margin: 4px 6px;
        }
        QMessageBox QPushButton:hover {
            background-color: #3B82F6;
        }
        QMessageBox QPushButton:pressed {
            background-color: #1D4ED8;
        }
        
        /* Bouton "Annuler" ou "No" - style secondaire */
        QMessageBox QPushButton[text="Annuler"] {
            background-color: #F1F5F9;
            color: #475569;
            border: 1px solid #E5E7EB;
        }
        QMessageBox QPushButton[text="Annuler"]:hover {
            background-color: #E5E7EB;
        }
        QMessageBox QPushButton[text="No"] {
            background-color: #F1F5F9;
            color: #475569;
            border: 1px solid #E5E7EB;
        }
        QMessageBox QPushButton[text="No"]:hover {
            background-color: #E5E7EB;
        }
        QMessageBox QPushButton[text="Non"] {
            background-color: #F1F5F9;
            color: #475569;
            border: 1px solid #E5E7EB;
        }
        QMessageBox QPushButton[text="Non"]:hover {
            background-color: #E5E7EB;
        }
        QMessageBox QPushButton[text="Cancel"] {
            background-color: #F1F5F9;
            color: #475569;
            border: 1px solid #E5E7EB;
        }
        QMessageBox QPushButton[text="Cancel"]:hover {
            background-color: #E5E7EB;
        }
        QMessageBox QPushButton[text="Oui"] {
            background-color: #2563EB;
            color: white;
            border: none;
        }
        QMessageBox QPushButton[text="Oui"]:hover {
            background-color: #3B82F6;
        }
        QMessageBox QPushButton[text="Yes"] {
            background-color: #2563EB;
            color: white;
            border: none;
        }
        QMessageBox QPushButton[text="Yes"]:hover {
            background-color: #3B82F6;
        }
        
        /* Icônes de la MessageBox */
        QMessageBox QLabel[class="qt-icon-label"] {
            background-color: transparent;
            padding: 10px;
        }
        
        /* Style pour le texte d'erreur en rouge */
        QMessageBox QLabel[text*="Erreur"] {
            color: #EF4444;
        }
    """


def apply_global_app_style(app: QApplication) -> None:
    app.setStyle('Fusion')
    app.setStyleSheet(get_global_app_stylesheet())
