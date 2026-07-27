"""
Page Paramètres - Style SIGB-CI avec boutons colorés centrés
SIGB-CI Gestion des Clients
"""
import os
import sys
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QFrame,
    QMessageBox, QScrollArea, QGroupBox
)
from PySide6.QtCore import Qt, Signal

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.security.hashing import hash_password, verify_password


class PasswordLineEdit(QWidget):
    """Champ de mot de passe avec bouton pour afficher/masquer - Style login"""
    
    def __init__(self, placeholder="", parent=None):
        super().__init__(parent)
        self.password_visible = False
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.line_edit = QLineEdit()
        self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.line_edit.setPlaceholderText(placeholder)
        self.line_edit.setMinimumHeight(48)
        self.line_edit.setObjectName("inputField")
        self.line_edit.setStyleSheet("""
            QLineEdit#inputField {
                border: 2px solid #E5E7EB;
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: white;
                color: #111827;
                font-family: 'Segoe UI', Inter, sans-serif;
            }
            QLineEdit#inputField:focus {
                border-color: #3B82F6;
                background: white;
            }
            QLineEdit#inputField[error="true"] {
                border-color: #F59E0B;
                background: #FFF7ED;
            }
        """)
        layout.addWidget(self.line_edit)
        
        self.toggle_button = QPushButton("👁")
        self.toggle_button.setFixedSize(32, 32)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #6B7280;
                font-size: 20px;
                padding: 0px;
            }
            QPushButton:hover {
                color: #3B82F6;
                background: transparent;
            }
            QPushButton:pressed {
                color: #2563EB;
                background: transparent;
            }
        """)
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.clicked.connect(self.toggle_password_visibility)
        layout.addWidget(self.toggle_button)
    
    def toggle_password_visibility(self):
        self.password_visible = not self.password_visible
        if self.password_visible:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_button.setText("🙈")
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: none;
                    color: #3B82F6;
                    font-size: 20px;
                    padding: 0px;
                }
                QPushButton:hover {
                    color: #2563EB;
                    background: transparent;
                }
            """)
        else:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_button.setText("👁")
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: none;
                    color: #6B7280;
                    font-size: 20px;
                    padding: 0px;
                }
                QPushButton:hover {
                    color: #3B82F6;
                    background: transparent;
                }
                QPushButton:pressed {
                    color: #2563EB;
                    background: transparent;
                }
            """)
    
    def text(self):
        return self.line_edit.text()
    
    def clear(self):
        self.line_edit.clear()
    
    def setProperty(self, name, value):
        self.line_edit.setProperty(name, value)
    
    def style(self):
        return self.line_edit.style()
    
    def setPlaceholderText(self, text):
        self.line_edit.setPlaceholderText(text)
    
    def setFocus(self):
        self.line_edit.setFocus()
    
    def returnPressed(self):
        return self.line_edit.returnPressed


class SettingsPage(QWidget):
    """Page Paramètres - Style SIGB-CI avec boutons colorés centrés"""
    
    settings_updated = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.current_user = auth.current_user
        
        self.setup_ui()
        self.apply_styles()
    
    def apply_styles(self):
        """Applique les styles CSS - Style identique au login"""
        self.setStyleSheet("""
            QWidget#settingsContainer {
                background: transparent;
            }
            
            /* Titres */
            QLabel#sectionTitle {
                font-size: 24px;
                font-weight: 700;
                color: #111827;
                background: transparent;
            }
            QLabel#sectionSubtitle {
                font-size: 14px;
                font-weight: 400;
                color: #6B7280;
                background: transparent;
            }
            QLabel#fieldLabel {
                font-weight: 600;
                color: #374151;
                font-size: 14px;
                background: transparent;
                padding-top: 8px;
            }
            
            /* Champs de saisie - identiques au login */
            QLineEdit#inputField {
                border: 2px solid #E5E7EB;
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: white;
                color: #111827;
                font-family: 'Segoe UI', Inter, sans-serif;
            }
            QLineEdit#inputField:focus {
                border-color: #3B82F6;
                background: white;
            }
            QLineEdit#inputField[error="true"] {
                border-color: #F59E0B;
                background: #FFF7ED;
            }
            
            /* GroupBox */
            QGroupBox {
                font-weight: 600;
                color: #111827;
                border: 1px solid #E5E7EB;
                border-radius: 16px;
                padding-top: 20px;
                margin-top: 8px;
                background: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 12px;
                background: white;
                font-size: 16px;
                color: #111827;
            }
            
            /* === BOUTONS AVEC COULEURS DIFFÉRENTES === */
            
            /* Bouton Enregistrer - Vert */
            QPushButton#saveBtn {
                background-color: #22C55E;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-size: 15px;
                font-weight: 600;
                min-height: 48px;
                min-width: 180px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }
            QPushButton#saveBtn:hover {
                background-color: #16A34A;
            }
            QPushButton#saveBtn:pressed {
                background-color: #15803D;
            }
            
            /* Bouton Annuler - Orange */
            QPushButton#cancelBtn {
                background-color: #F59E0B;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-size: 15px;
                font-weight: 600;
                min-height: 48px;
                min-width: 180px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }
            QPushButton#cancelBtn:hover {
                background-color: #D97706;
            }
            QPushButton#cancelBtn:pressed {
                background-color: #B45309;
            }
            
            /* Bouton Effacer - Rouge */
            QPushButton#clearBtn {
                background-color: #EF4444;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-size: 15px;
                font-weight: 600;
                min-height: 48px;
                min-width: 180px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }
            QPushButton#clearBtn:hover {
                background-color: #DC2626;
            }
            QPushButton#clearBtn:pressed {
                background-color: #B91C1C;
            }
            
            /* Scroll Area */
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #F1F5F9;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #CBD5E1;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94A3B8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            
            /* Conseils de sécurité */
            QLabel#tipLabel {
                color: #6B7280;
                font-size: 13px;
                padding: 4px 0;
                background: transparent;
            }
            
            QFrame#tipsContainer {
                background: #F0FDF4;
                border: 1px solid #BBF7D0;
                border-radius: 12px;
                padding: 16px 20px;
            }
            QLabel#tipsTitle {
                font-size: 14px;
                font-weight: 600;
                color: #166534;
            }
            
            QLabel#errorLabel {
                color: #F59E0B;
                font-size: 14px;
                background: #FFF7ED;
                padding: 8px 12px;
                border-radius: 8px;
                border: 1px solid #F59E0B;
            }
        """)
    
    def setup_ui(self):
        """Configure l'interface"""
        self.setObjectName("settingsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 24)
        main_layout.setSpacing(20)
        
        # === EN-TÊTE ===
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)
        
        title = QLabel("Paramètres")
        title.setObjectName("sectionTitle")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Gérez vos préférences et votre sécurité")
        subtitle.setObjectName("sectionSubtitle")
        header_layout.addWidget(subtitle)
        
        main_layout.addLayout(header_layout)
        
        # Zone scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(24)
        scroll_layout.setContentsMargins(0, 8, 0, 8)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # === CHANGEMENT DE MOT DE PASSE ===
        password_group = QGroupBox("Changer le mot de passe")
        password_group.setStyleSheet("""
            QGroupBox {
                background: white;
                border: 1px solid #E5E7EB;
                border-radius: 16px;
                padding-top: 20px;
                margin-top: 8px;
            }
            QGroupBox::title {
                font-size: 16px;
                font-weight: 600;
                color: #111827;
                left: 20px;
                padding: 0 12px;
                background: white;
            }
        """)
        
        password_layout = QVBoxLayout(password_group)
        password_layout.setSpacing(16)
        password_layout.setContentsMargins(24, 20, 24, 24)
        
        # Mot de passe actuel
        lbl_current = QLabel("Mot de passe actuel *")
        lbl_current.setObjectName("fieldLabel")
        password_layout.addWidget(lbl_current)
        
        self.input_current_password = PasswordLineEdit("Entrez votre mot de passe actuel")
        password_layout.addWidget(self.input_current_password)
        
        # Nouveau mot de passe
        lbl_new = QLabel("Nouveau mot de passe *")
        lbl_new.setObjectName("fieldLabel")
        password_layout.addWidget(lbl_new)
        
        self.input_new_password = PasswordLineEdit("Entrez votre nouveau mot de passe")
        password_layout.addWidget(self.input_new_password)
        
        # Confirmation
        lbl_confirm = QLabel("Confirmer le mot de passe *")
        lbl_confirm.setObjectName("fieldLabel")
        password_layout.addWidget(lbl_confirm)
        
        self.input_confirm_password = PasswordLineEdit("Confirmez votre nouveau mot de passe")
        password_layout.addWidget(self.input_confirm_password)
        
        # Message d'erreur
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("errorLabel")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        password_layout.addWidget(self.lbl_error)
        
        scroll_layout.addWidget(password_group)
        
        # === CONSEILS DE SÉCURITÉ ===
        tips_container = QFrame()
        tips_container.setObjectName("tipsContainer")
        tips_container.setStyleSheet("""
            QFrame#tipsContainer {
                background: #F0FDF4;
                border: 1px solid #BBF7D0;
                border-radius: 16px;
                padding: 20px 24px;
            }
        """)
        
        tips_layout = QVBoxLayout(tips_container)
        tips_layout.setSpacing(8)
        
        tips_title = QLabel("Conseils de sécurité")
        tips_title.setObjectName("tipsTitle")
        tips_title.setStyleSheet("font-size: 15px; font-weight: 600; color: #166534;")
        tips_layout.addWidget(tips_title)
        
        tips = [
            "• Utilisez un mot de passe d'au moins 8 caractères",
            "• Mélangez lettres majuscules, minuscules, chiffres et symboles",
            "• Évitez les mots courants ou les informations personnelles",
            "• Changez régulièrement votre mot de passe (tous les 3 mois)",
            "• N'utilisez pas le même mot de passe sur plusieurs sites"
        ]
        
        for tip in tips:
            tip_label = QLabel(tip)
            tip_label.setObjectName("tipLabel")
            tips_layout.addWidget(tip_label)
        
        scroll_layout.addWidget(tips_container)
        
        scroll_layout.addStretch()
        
        # === BOUTONS AVEC COULEURS DIFFÉRENTES CENTRÉS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Centrer les boutons
        
        # Bouton Effacer - Rouge
        self.btn_clear = QPushButton("🗑️ Effacer")
        self.btn_clear.setObjectName("clearBtn")
        self.btn_clear.clicked.connect(self.clear_fields)
        btn_layout.addWidget(self.btn_clear)
        
        # Bouton Annuler - Orange
        self.btn_cancel = QPushButton("✖️ Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.clicked.connect(self.clear_fields)
        btn_layout.addWidget(self.btn_cancel)
        
        # Bouton Enregistrer - Vert
        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.clicked.connect(self.change_password)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def clear_fields(self):
        """Efface tous les champs"""
        self.input_current_password.clear()
        self.input_new_password.clear()
        self.input_confirm_password.clear()
        
        # Réinitialiser les icônes des boutons
        for field in [self.input_current_password, self.input_new_password, self.input_confirm_password]:
            field.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            field.toggle_button.setText("👁")
        
        # Retirer les styles d'erreur
        for field in [self.input_current_password, self.input_new_password, self.input_confirm_password]:
            field.setProperty("error", False)
            self.style().polish(field)
        
        self.lbl_error.setVisible(False)
    
    def show_error(self, message: str):
        """Affiche un message d'erreur"""
        self.lbl_error.setText(f"! {message}")
        self.lbl_error.setVisible(True)
    
    def change_password(self):
        """Change le mot de passe de l'utilisateur"""
        current = self.input_current_password.text().strip()
        new_password = self.input_new_password.text().strip()
        confirm = self.input_confirm_password.text().strip()
        
        # Réinitialiser les styles d'erreur
        for field in [self.input_current_password, self.input_new_password, self.input_confirm_password]:
            field.setProperty("error", False)
            self.style().polish(field)
        
        self.lbl_error.setVisible(False)
        
        # Vérifications
        if not current:
            self.show_error("Veuillez entrer votre mot de passe actuel")
            self.input_current_password.setProperty("error", True)
            self.style().polish(self.input_current_password)
            return
        
        if not new_password:
            self.show_error("Veuillez entrer un nouveau mot de passe")
            self.input_new_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            return
        
        if not confirm:
            self.show_error("Veuillez confirmer votre nouveau mot de passe")
            self.input_confirm_password.setProperty("error", True)
            self.style().polish(self.input_confirm_password)
            return
        
        # Vérifier que le nouveau mot de passe correspond à la confirmation
        if new_password != confirm:
            self.show_error("Les mots de passe ne correspondent pas")
            self.input_new_password.setProperty("error", True)
            self.input_confirm_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            self.style().polish(self.input_confirm_password)
            return
        
        # Vérifier la longueur du nouveau mot de passe
        if len(new_password) < 8:
            self.show_error("Le mot de passe doit contenir au moins 8 caractères")
            self.input_new_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            return
        
        try:
            # Récupérer l'utilisateur
            assert self.current_user is not None
            user = db.execute_one(
                "SELECT id, mot_de_passe_hash FROM utilisateurs WHERE id = %s",
                (self.current_user.id,)
            )
            
            if not user:
                QMessageBox.critical(
                    self,
                    "Erreur",
                    "Utilisateur non trouvé.",
                    QMessageBox.StandardButton.Ok
                )
                return
            
            hashed_password_from_db = user.get('mot_de_passe_hash')
            
            if not hashed_password_from_db:
                QMessageBox.critical(
                    self,
                    "Erreur",
                    "Mot de passe non trouvé dans la base de données.",
                    QMessageBox.StandardButton.Ok
                )
                return
            
            # Vérifier que le mot de passe actuel est correct
            if not verify_password(current, hashed_password_from_db):
                self.show_error("Mot de passe actuel incorrect")
                self.input_current_password.setProperty("error", True)
                self.style().polish(self.input_current_password)
                return
            
            # Hacher le nouveau mot de passe
            hashed_new_password = hash_password(new_password)
            
            # Mettre à jour dans la base
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s WHERE id = %s",
                (hashed_new_password, self.current_user.id)
            )
            
            QMessageBox.information(
                self,
                "Succès",
                "Votre mot de passe a été changé avec succès !",
                QMessageBox.StandardButton.Ok
            )
            
            # Effacer les champs
            self.clear_fields()
            self.settings_updated.emit()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Erreur",
                f"Erreur lors du changement de mot de passe:\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )
    
    def __del__(self):
        """Nettoyage"""
        pass