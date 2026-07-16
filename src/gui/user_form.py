"""
Formulaire d'ajout/modification d'utilisateur
SIGB-CI Gestion des Clients
"""
import sys
import os
import secrets
import string
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QScrollArea, QCheckBox,
    QGroupBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.security.hashing import hash_password


class UserForm(QWidget):
    """Formulaire utilisateur en pleine page"""
    
    back_to_list = Signal()
    user_saved = Signal()
    
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        
        self.user_data = user_data
        self.is_edit_mode = user_data is not None
        self.generated_password = None
        
        self.setup_ui()
        self.apply_styles()
        
        if self.is_edit_mode:
            self.load_user_data()
    
    def apply_styles(self):
        """Applique les styles CSS"""
        self.setStyleSheet("""
            QWidget#formContainer {
                background: #F8FAFC;
                border-radius: 16px;
            }
            
            QLabel#title {
                font-size: 22px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#subtitle {
                font-size: 14px;
                color: #64748B;
            }
            QLabel#fieldLabel {
                font-weight: 600;
                color: #334155;
                font-size: 13px;
                background: transparent;
            }
            
            QLineEdit, QComboBox {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 38px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QLineEdit:focus, QComboBox:focus {
                border-color: #4F46E5;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
            
            QComboBox {
                padding: 10px 14px;
                min-height: 38px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QComboBox:hover {
                border-color: #94A3B8;
            }
            QComboBox:focus {
                border-color: #4F46E5;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
                background: transparent;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #64748B;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 4px;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                color: #0F172A;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #F1F5F9;
            }
            QComboBox QAbstractItemView::item:selected {
                background: #EEF2FF;
                color: #4F46E5;
            }
            
            QCheckBox {
                color: #334155;
                font-weight: 500;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #CBD5E1;
                border-radius: 4px;
                background: #FFFFFF;
            }
            QCheckBox::indicator:checked {
                background: #4F46E5;
                border-color: #4F46E5;
            }
            
            QPushButton#saveBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 28px;
                font-size: 15px;
                font-weight: 700;
                min-height: 40px;
            }
            QPushButton#saveBtn:hover {
                background: #4338CA;
            }
            
            QPushButton#cancelBtn {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 10px;
                padding: 12px 28px;
                font-size: 15px;
                font-weight: 600;
                min-height: 40px;
            }
            QPushButton#cancelBtn:hover {
                background: #E2E8F0;
            }
            
            QPushButton#generateBtn {
                background: #F59E0B;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                min-height: 36px;
            }
            QPushButton#generateBtn:hover {
                background: #D97706;
            }
            
            QFrame#divider {
                background: #E2E8F0;
                border: none;
            }
            
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                width: 6px;
                background: transparent;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #CBD5E1;
                border-radius: 3px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94A3B8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
    
    def setup_ui(self):
        """Configure l'interface du formulaire"""
        self.setObjectName("formContainer")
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
        
        title = QLabel("👤 Nouvel utilisateur" if not self.is_edit_mode else "✏️ Modifier l'utilisateur")
        title.setObjectName("title")
        header_left.addWidget(title)
        
        subtitle = QLabel("Remplissez les informations de l'utilisateur")
        subtitle.setObjectName("subtitle")
        header_left.addWidget(subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        btn_back = QPushButton("← Retour")
        btn_back.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #64748B;
                border: none;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover {
                color: #0F172A;
                background: #F1F5F9;
                border-radius: 8px;
            }
        """)
        btn_back.clicked.connect(self.back_to_list.emit)
        header_layout.addWidget(btn_back)
        
        main_layout.addWidget(header)
        
        # Zone scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(16)
        scroll_layout.setContentsMargins(30, 20, 30, 20)
        
        # === GRILLE FORMULAIRE ===
        grid = QGridLayout()
        grid.setVerticalSpacing(12)
        grid.setHorizontalSpacing(20)
        grid.setColumnStretch(1, 1)
        
        # Nom
        lbl_nom = QLabel("Nom *")
        lbl_nom.setObjectName("fieldLabel")
        grid.addWidget(lbl_nom, 0, 0)
        
        self.input_nom = QLineEdit()
        self.input_nom.setPlaceholderText("Kouadio")
        grid.addWidget(self.input_nom, 0, 1)
        
        # Email
        lbl_email = QLabel("Email *")
        lbl_email.setObjectName("fieldLabel")
        grid.addWidget(lbl_email, 1, 0)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("utilisateur@agence.ci")
        grid.addWidget(self.input_email, 1, 1)
        
        # Rôle
        lbl_role = QLabel("Rôle *")
        lbl_role.setObjectName("fieldLabel")
        grid.addWidget(lbl_role, 2, 0)
        
        self.combo_role = QComboBox()
        self.combo_role.addItems(["agent", "secretaire"])
        grid.addWidget(self.combo_role, 2, 1)
        
        # Mot de passe (seulement en création)
        if not self.is_edit_mode:
            lbl_password = QLabel("Mot de passe *")
            lbl_password.setObjectName("fieldLabel")
            grid.addWidget(lbl_password, 3, 0)
            
            password_layout = QHBoxLayout()
            password_layout.setSpacing(8)
            
            self.input_password = QLineEdit()
            self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
            self.input_password.setPlaceholderText("••••••••")
            password_layout.addWidget(self.input_password)
            
            btn_generate = QPushButton("🎲 Générer")
            btn_generate.setObjectName("generateBtn")
            btn_generate.clicked.connect(self.generate_password)
            password_layout.addWidget(btn_generate)
            
            grid.addLayout(password_layout, 3, 1)
        
        # 2FA - OBLIGATOIRE donc pas de checkbox, juste un message
        lbl_2fa = QLabel("Double authentification")
        lbl_2fa.setObjectName("fieldLabel")
        grid.addWidget(lbl_2fa, 4, 0)
        
        self.lbl_2fa_status = QLabel("✅ Activée par défaut")
        self.lbl_2fa_status.setStyleSheet("color: #10B981; font-weight: 600;")
        grid.addWidget(self.lbl_2fa_status, 4, 1)
        
        # Actif
        lbl_actif = QLabel("Statut du compte")
        lbl_actif.setObjectName("fieldLabel")
        grid.addWidget(lbl_actif, 5, 0)
        
        self.check_actif = QCheckBox("Compte actif")
        self.check_actif.setChecked(True)
        grid.addWidget(self.check_actif, 5, 1)
        
        scroll_layout.addLayout(grid)
        
        # === BOUTONS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()
        
        self.btn_cancel = QPushButton("❌ Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.clicked.connect(self.back_to_list.emit)
        
        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.clicked.connect(self.save_user)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def generate_password(self):
        """Génère un mot de passe aléatoire"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        self.generated_password = ''.join(secrets.choice(alphabet) for _ in range(12))
        self.input_password.setText(self.generated_password)
        self.input_password.setEchoMode(QLineEdit.EchoMode.Normal)
        
        QMessageBox.information(
            self,
            "🔑 Mot de passe généré",
            f"Mot de passe: {self.generated_password}\n\n"
            "⚠️ Notez ce mot de passe ! L'utilisateur devra le changer à la première connexion.",
            QMessageBox.StandardButton.Ok
        )
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
    
    def load_user_data(self):
        """Charge les données de l'utilisateur pour modification"""
        if not self.user_data:
            return
        
        self.input_nom.setText(self.user_data.get('nom', ''))
        self.input_email.setText(self.user_data.get('email', ''))
        
        role = self.user_data.get('role', 'agent')
        index = self.combo_role.findText(role)
        if index >= 0:
            self.combo_role.setCurrentIndex(index)
        
        self.check_actif.setChecked(self.user_data.get('actif', True))
    
    def save_user(self):
        """Enregistre l'utilisateur"""
        nom = self.input_nom.text().strip()
        email = self.input_email.text().strip().lower()
        role = self.combo_role.currentText()
        actif = self.check_actif.isChecked()
        
        # Validation
        errors = []
        self.input_nom.setProperty("error", False)
        self.input_email.setProperty("error", False)
        self.style().polish(self.input_nom)
        self.style().polish(self.input_email)
        
        if not nom:
            errors.append("Nom")
            self.input_nom.setProperty("error", True)
            self.style().polish(self.input_nom)
        
        if not email:
            errors.append("Email")
            self.input_email.setProperty("error", True)
            self.style().polish(self.input_email)
        
        if errors:
            QMessageBox.warning(
                self,
                "⚠️ Champs obligatoires",
                "Veuillez remplir les champs suivants:\n- " + "\n- ".join(errors),
                QMessageBox.StandardButton.Ok
            )
            return
        
        # Vérifier si l'email existe déjà
        existing = db.execute_one(
            "SELECT id FROM utilisateurs WHERE email = %s AND id != %s",
            (email, self.user_data.get('id', 0) if self.user_data else 0)
        )
        if existing:
            QMessageBox.warning(
                self,
                "Email existant",
                "Cet email est déjà utilisé par un autre utilisateur.",
                QMessageBox.StandardButton.Ok
            )
            self.input_email.setProperty("error", True)
            self.style().polish(self.input_email)
            return
        
        try:
            if self.is_edit_mode:
                # Mise à jour
                db.execute_query("""
                    UPDATE utilisateurs SET
                        nom = %s,
                        email = %s,
                        role = %s,
                        actif = %s
                    WHERE id = %s
                """, (nom, email, role, actif, self.user_data['id']))
                
                QMessageBox.information(self, "✅ Succès", "Utilisateur modifié avec succès !", QMessageBox.StandardButton.Ok)
            else:
                # Nouvel utilisateur
                password = self.input_password.text().strip()
                if not password:
                    QMessageBox.warning(self, "⚠️ Mot de passe", "Veuillez saisir un mot de passe.", QMessageBox.StandardButton.Ok)
                    return
                
                if len(password) < 8:
                    QMessageBox.warning(self, "⚠️ Mot de passe", "Le mot de passe doit contenir au moins 8 caractères.", QMessageBox.StandardButton.Ok)
                    return
                
                hashed_password = hash_password(password)
                
                db.insert_and_get_id("""
                    INSERT INTO utilisateurs (
                        nom, email, mot_de_passe_hash, role,
                        deux_fa_active, actif, doit_changer_mdp,
                        date_creation
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (nom, email, hashed_password, role, False, actif, True, datetime.now()))
                
                QMessageBox.information(
                    self,
                    "✅ Succès",
                    f"Utilisateur {nom} créé avec succès !\n\n"
                    f"📧 Email: {email}\n"
                    f"🔑 Mot de passe: {password}\n\n"
                    "⚠️ L'utilisateur devra changer son mot de passe à la première connexion.",
                    QMessageBox.StandardButton.Ok
                )
            
            self.user_saved.emit()
            self.back_to_list.emit()
            
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)