"""
Page Paramètres - Version simplifiée avec affichage du mot de passe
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


class SettingsPage(QWidget):
    """Page Paramètres simplifiée - Changement de mot de passe avec affichage"""
    
    settings_updated = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.current_user = auth.current_user
        
        self.setup_ui()
        self.apply_styles()
    
    def apply_styles(self):
        """Applique les styles CSS"""
        self.setStyleSheet("""
            QWidget#settingsContainer {
                background: #F8FAFC;
                border-radius: 16px;
            }
            
            QLabel#sectionTitle {
                font-size: 22px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#sectionSubtitle {
                font-size: 14px;
                color: #64748B;
            }
            QLabel#fieldLabel {
                font-weight: 600;
                color: #334155;
                font-size: 14px;
                background: transparent;
            }
            
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 42px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
            
            QGroupBox {
                font-weight: 600;
                color: #0F172A;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding-top: 16px;
                margin-top: 8px;
                background: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 10px;
                background: #FFFFFF;
            }
            
            QPushButton#saveBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 32px;
                font-size: 15px;
                font-weight: 700;
                min-height: 44px;
            }
            QPushButton#saveBtn:hover {
                background: #4338CA;
            }
            
            QPushButton#cancelBtn {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 10px;
                padding: 12px 32px;
                font-size: 15px;
                font-weight: 600;
                min-height: 44px;
            }
            QPushButton#cancelBtn:hover {
                background: #E2E8F0;
            }
            
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                width: 8px;
                background: transparent;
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
            
            QFrame#userInfo {
                background: #F1F5F9;
                border-radius: 12px;
                padding: 16px;
            }
            QLabel#userNameDisplay {
                font-size: 16px;
                font-weight: 600;
                color: #0F172A;
            }
            QLabel#userEmailDisplay {
                font-size: 13px;
                color: #64748B;
            }
            
            QFrame#passwordFieldContainer {
                background: #FFFFFF;
                border-radius: 10px;
            }
        """)
    
    def setup_ui(self):
        """Configure l'interface"""
        self.setObjectName("settingsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # En-tête
        header = QFrame()
        header.setStyleSheet("background: white; border-bottom: 1px solid #E2E8F0; padding: 16px 24px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        header_left = QVBoxLayout()
        header_left.setSpacing(2)
        
        title = QLabel("⚙️ Paramètres")
        title.setObjectName("sectionTitle")
        header_left.addWidget(title)
        
        subtitle = QLabel("Gestion du compte utilisateur")
        subtitle.setObjectName("sectionSubtitle")
        header_left.addWidget(subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        main_layout.addWidget(header)
        
        # Zone scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        scroll_layout.setContentsMargins(40, 30, 40, 30)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # === INFORMATIONS UTILISATEUR ===
        user_info_frame = QFrame()
        user_info_frame.setObjectName("userInfo")
        user_info_layout = QHBoxLayout(user_info_frame)
        user_info_layout.setSpacing(16)
        
        # Avatar
        avatar_label = QLabel("👤")
        avatar_label.setStyleSheet("font-size: 48px;")
        user_info_layout.addWidget(avatar_label)
        
        # Infos
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        # Nom de l'utilisateur
        user_name = self.current_user.nom if self.current_user else "Utilisateur"
        name_label = QLabel(user_name)
        name_label.setObjectName("userNameDisplay")
        info_layout.addWidget(name_label)
        
        # Email de l'utilisateur
        user_email = self.current_user.email if self.current_user else "email@exemple.com"
        email_label = QLabel(user_email)
        email_label.setObjectName("userEmailDisplay")
        info_layout.addWidget(email_label)
        
        # Rôle de l'utilisateur
        role = self.current_user.role if self.current_user and hasattr(self.current_user, 'role') else "Administrateur"
        role_label = QLabel(f"Rôle: {role}")
        role_label.setStyleSheet("color: #64748B; font-size: 12px;")
        info_layout.addWidget(role_label)
        
        user_info_layout.addLayout(info_layout)
        user_info_layout.addStretch()
        
        scroll_layout.addWidget(user_info_frame)
        
        # === CHANGEMENT DE MOT DE PASSE ===
        password_group = QGroupBox("🔒 Changer le mot de passe")
        password_layout = QGridLayout(password_group)
        password_layout.setVerticalSpacing(14)
        password_layout.setHorizontalSpacing(20)
        password_layout.setColumnStretch(1, 1)
        password_layout.setContentsMargins(20, 16, 20, 20)
        
        # Mot de passe actuel
        lbl_current = QLabel("Mot de passe actuel *")
        lbl_current.setObjectName("fieldLabel")
        password_layout.addWidget(lbl_current, 0, 0)
        
        # Conteneur pour le champ + bouton afficher
        current_container = QWidget()
        current_container.setObjectName("passwordFieldContainer")
        current_layout = QHBoxLayout(current_container)
        current_layout.setContentsMargins(0, 0, 0, 0)
        current_layout.setSpacing(8)
        
        self.input_current_password = QLineEdit()
        self.input_current_password.setPlaceholderText("Entrez votre mot de passe actuel")
        self.input_current_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_current_password.setMinimumHeight(42)
        current_layout.addWidget(self.input_current_password)
        
        btn_show_current = QPushButton("👁️")
        btn_show_current.setFixedSize(40, 40)
        btn_show_current.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                font-size: 18px;
                color: #64748B;
            }
            QPushButton:hover {
                color: #0F172A;
                background: #F1F5F9;
                border-radius: 8px;
            }
        """)
        btn_show_current.setToolTip("Afficher/Masquer le mot de passe")
        btn_show_current.clicked.connect(lambda: self.toggle_password_visibility(self.input_current_password, btn_show_current))
        current_layout.addWidget(btn_show_current)
        
        password_layout.addWidget(current_container, 0, 1)
        
        # Nouveau mot de passe
        lbl_new = QLabel("Nouveau mot de passe *")
        lbl_new.setObjectName("fieldLabel")
        password_layout.addWidget(lbl_new, 1, 0)
        
        new_container = QWidget()
        new_container.setObjectName("passwordFieldContainer")
        new_layout = QHBoxLayout(new_container)
        new_layout.setContentsMargins(0, 0, 0, 0)
        new_layout.setSpacing(8)
        
        self.input_new_password = QLineEdit()
        self.input_new_password.setPlaceholderText("Entrez votre nouveau mot de passe")
        self.input_new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_new_password.setMinimumHeight(42)
        new_layout.addWidget(self.input_new_password)
        
        btn_show_new = QPushButton("👁️")
        btn_show_new.setFixedSize(40, 40)
        btn_show_new.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                font-size: 18px;
                color: #64748B;
            }
            QPushButton:hover {
                color: #0F172A;
                background: #F1F5F9;
                border-radius: 8px;
            }
        """)
        btn_show_new.setToolTip("Afficher/Masquer le mot de passe")
        btn_show_new.clicked.connect(lambda: self.toggle_password_visibility(self.input_new_password, btn_show_new))
        new_layout.addWidget(btn_show_new)
        
        password_layout.addWidget(new_container, 1, 1)
        
        # Confirmation
        lbl_confirm = QLabel("Confirmer le mot de passe *")
        lbl_confirm.setObjectName("fieldLabel")
        password_layout.addWidget(lbl_confirm, 2, 0)
        
        confirm_container = QWidget()
        confirm_container.setObjectName("passwordFieldContainer")
        confirm_layout = QHBoxLayout(confirm_container)
        confirm_layout.setContentsMargins(0, 0, 0, 0)
        confirm_layout.setSpacing(8)
        
        self.input_confirm_password = QLineEdit()
        self.input_confirm_password.setPlaceholderText("Confirmez votre nouveau mot de passe")
        self.input_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_confirm_password.setMinimumHeight(42)
        confirm_layout.addWidget(self.input_confirm_password)
        
        btn_show_confirm = QPushButton("👁️")
        btn_show_confirm.setFixedSize(40, 40)
        btn_show_confirm.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                font-size: 18px;
                color: #64748B;
            }
            QPushButton:hover {
                color: #0F172A;
                background: #F1F5F9;
                border-radius: 8px;
            }
        """)
        btn_show_confirm.setToolTip("Afficher/Masquer le mot de passe")
        btn_show_confirm.clicked.connect(lambda: self.toggle_password_visibility(self.input_confirm_password, btn_show_confirm))
        confirm_layout.addWidget(btn_show_confirm)
        
        password_layout.addWidget(confirm_container, 2, 1)
        
        scroll_layout.addWidget(password_group)
        
        # === CONSEILS DE SÉCURITÉ ===
        tips_group = QGroupBox("💡 Conseils de sécurité")
        tips_layout = QVBoxLayout(tips_group)
        tips_layout.setSpacing(6)
        tips_layout.setContentsMargins(16, 12, 16, 16)
        
        tips = [
            "• Utilisez un mot de passe d'au moins 8 caractères",
            "• Mélangez lettres majuscules, minuscules, chiffres et symboles",
            "• Évitez les mots courants ou les informations personnelles",
            "• Changez régulièrement votre mot de passe (tous les 3 mois)",
            "• N'utilisez pas le même mot de passe sur plusieurs sites"
        ]
        
        for tip in tips:
            tip_label = QLabel(tip)
            tip_label.setStyleSheet("color: #475569; font-size: 13px; padding: 2px 0;")
            tips_layout.addWidget(tip_label)
        
        scroll_layout.addWidget(tips_group)
        
        scroll_layout.addStretch()
        
        # === BOUTONS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()
        
        self.btn_clear = QPushButton("🔄 Effacer")
        self.btn_clear.setObjectName("cancelBtn")
        self.btn_clear.clicked.connect(self.clear_fields)
        btn_layout.addWidget(self.btn_clear)
        
        self.btn_save = QPushButton("💾 Changer le mot de passe")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.clicked.connect(self.change_password)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def toggle_password_visibility(self, line_edit, button):
        """Affiche ou masque le mot de passe"""
        if line_edit.echoMode() == QLineEdit.EchoMode.Password:
            line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            button.setText("🙈")
            button.setToolTip("Masquer le mot de passe")
        else:
            line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            button.setText("👁️")
            button.setToolTip("Afficher le mot de passe")
    
    def clear_fields(self):
        """Efface tous les champs"""
        self.input_current_password.clear()
        self.input_new_password.clear()
        self.input_confirm_password.clear()
        
        # Réinitialiser les icônes des boutons
        for field in [self.input_current_password, self.input_new_password, self.input_confirm_password]:
            field.setEchoMode(QLineEdit.EchoMode.Password)
        
        # Retirer les styles d'erreur
        for field in [self.input_current_password, self.input_new_password, self.input_confirm_password]:
            field.setProperty("error", False)
            self.style().polish(field)
    
    def change_password(self):
        """Change le mot de passe de l'utilisateur"""
        current = self.input_current_password.text().strip()
        new_password = self.input_new_password.text().strip()
        confirm = self.input_confirm_password.text().strip()
        
        # Réinitialiser les styles d'erreur
        for field in [self.input_current_password, self.input_new_password, self.input_confirm_password]:
            field.setProperty("error", False)
            self.style().polish(field)
        
        # Vérifications
        errors = []
        
        if not current:
            errors.append("Le mot de passe actuel est requis")
            self.input_current_password.setProperty("error", True)
            self.style().polish(self.input_current_password)
        
        if not new_password:
            errors.append("Le nouveau mot de passe est requis")
            self.input_new_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
        
        if not confirm:
            errors.append("La confirmation du mot de passe est requise")
            self.input_confirm_password.setProperty("error", True)
            self.style().polish(self.input_confirm_password)
        
        if errors:
            QMessageBox.warning(
                self,
                "⚠️ Champs obligatoires",
                "Veuillez remplir tous les champs:\n- " + "\n- ".join(errors),
                QMessageBox.StandardButton.Ok
            )
            return
        
        # Vérifier que le nouveau mot de passe correspond à la confirmation
        if new_password != confirm:
            QMessageBox.warning(
                self,
                "⚠️ Erreur",
                "Le nouveau mot de passe et la confirmation ne correspondent pas.",
                QMessageBox.StandardButton.Ok
            )
            self.input_new_password.setProperty("error", True)
            self.input_confirm_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            self.style().polish(self.input_confirm_password)
            return
        
        # Vérifier la longueur du nouveau mot de passe
        if len(new_password) < 8:
            QMessageBox.warning(
                self,
                "⚠️ Mot de passe trop court",
                "Le mot de passe doit contenir au moins 8 caractères.",
                QMessageBox.StandardButton.Ok
            )
            self.input_new_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            return
        
        try:
            # Récupérer l'utilisateur avec la colonne mot_de_passe_hash
            user = db.execute_one(
                "SELECT id, mot_de_passe_hash FROM utilisateurs WHERE id = %s",
                (self.current_user.id,)
            )
            
            if not user:
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    "Utilisateur non trouvé.",
                    QMessageBox.StandardButton.Ok
                )
                return
            
            hashed_password_from_db = user.get('mot_de_passe_hash')
            
            if not hashed_password_from_db:
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    "Mot de passe non trouvé dans la base de données.",
                    QMessageBox.StandardButton.Ok
                )
                return
            
            # Vérifier que le mot de passe actuel est correct
            if not verify_password(current, hashed_password_from_db):
                QMessageBox.warning(
                    self,
                    "⚠️ Erreur",
                    "Le mot de passe actuel est incorrect.",
                    QMessageBox.StandardButton.Ok
                )
                self.input_current_password.setProperty("error", True)
                self.style().polish(self.input_current_password)
                return
            
            # Hacher le nouveau mot de passe
            hashed_new_password = hash_password(new_password)
            
            # Mettre à jour dans la base avec la bonne colonne
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s WHERE id = %s",
                (hashed_new_password, self.current_user.id)
            )
            
            QMessageBox.information(
                self,
                "✅ Succès",
                "Votre mot de passe a été changé avec succès !",
                QMessageBox.StandardButton.Ok
            )
            
            # Effacer les champs
            self.clear_fields()
            self.settings_updated.emit()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors du changement de mot de passe:\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )
    
    def __del__(self):
        """Nettoyage"""
        pass