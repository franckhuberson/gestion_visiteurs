"""
Gestionnaire de MessageBox personnalisé pour SIGB-CI
Style blanc et professionnel
"""
from PySide6.QtWidgets import QMessageBox, QWidget
from PySide6.QtCore import Qt

# Style CSS pour les MessageBox
MESSAGEBOX_STYLE = """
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
    
    /* Bouton "Annuler" ou "Non" - style secondaire */
    QMessageBox QPushButton[text="Annuler"] {
        background-color: #F1F5F9;
        color: #475569;
        border: 1px solid #E5E7EB;
    }
    QMessageBox QPushButton[text="Annuler"]:hover {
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
    QMessageBox QPushButton[text="No"] {
        background-color: #F1F5F9;
        color: #475569;
        border: 1px solid #E5E7EB;
    }
    QMessageBox QPushButton[text="No"]:hover {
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
    
    /* Bouton "Oui" - style principal */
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


class MessageBox:
    """Classe utilitaire pour afficher des MessageBox stylisées"""
    
    @staticmethod
    def _create_messagebox(parent: QWidget = None) -> QMessageBox:
        """Crée une MessageBox avec le style appliqué"""
        msg = QMessageBox(parent) if parent else QMessageBox()
        msg.setStyleSheet(MESSAGEBOX_STYLE)
        return msg
    
    @staticmethod
    def information(parent: QWidget, title: str, message: str) -> int:
        """Affiche une MessageBox d'information"""
        msg = MessageBox._create_messagebox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        return msg.exec()
    
    @staticmethod
    def warning(parent: QWidget, title: str, message: str) -> int:
        """Affiche une MessageBox d'avertissement"""
        msg = MessageBox._create_messagebox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        return msg.exec()
    
    @staticmethod
    def critical(parent: QWidget, title: str, message: str) -> int:
        """Affiche une MessageBox d'erreur"""
        msg = MessageBox._create_messagebox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        return msg.exec()
    
    @staticmethod
    def question(parent: QWidget, title: str, message: str) -> int:
        """
        Affiche une MessageBox de question avec les boutons "Oui" et "Non"
        
        Returns:
            int: QMessageBox.StandardButton.Yes si "Oui" est cliqué, sinon QMessageBox.StandardButton.No
        """
        msg = MessageBox._create_messagebox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Question)
        
        # Créer des boutons personnalisés en français
        btn_oui = msg.addButton("Oui", QMessageBox.ButtonRole.YesRole)
        btn_non = msg.addButton("Non", QMessageBox.ButtonRole.NoRole)
        
        # Définir le bouton par défaut
        msg.setDefaultButton(btn_oui)
        
        # Exécuter et retourner le résultat
        msg.exec()
        
        # Retourner le bouton cliqué
        if msg.clickedButton() == btn_oui:
            return QMessageBox.StandardButton.Yes
        else:
            return QMessageBox.StandardButton.No
    
    @staticmethod
    def about(parent: QWidget, title: str, message: str) -> int:
        """Affiche une MessageBox 'À propos'"""
        msg = MessageBox._create_messagebox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.NoIcon)
        return msg.exec()