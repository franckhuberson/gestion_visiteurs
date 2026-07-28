"""
Formulaire d'ajout/modification d'utilisateur
SIGB-CI Gestion des Clients - Style harmonisé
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
from src.utils.message_box import MessageBox  # ✅ Import de MessageBox


class PasswordLineEdit(QWidget):
    """Champ de mot de passe avec bouton pour afficher/masquer - Style SIGB-CI"""
    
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


class UserForm(QWidget):
    """Formulaire utilisateur en pleine page - Style SIGB-CI"""
    
    back_to_list = Signal()
    user_saved = Signal()
    
    # Couleurs harmonisées avec le design SIGB-CI
    COLORS = {
        'primary': '#2563EB',
        'primary_light': '#3B82F6',
        'primary_dark': '#1D4ED8',
        'success': '#22C55E',
        'warning': '#F59E0B',
        'danger': '#EF4444',
        'text': '#111827',
        'text_secondary': '#6B7280',
        'text_light': '#9CA3AF',
        'border': '#E5E7EB',
        'bg': '#F5F7FA',
        'white': '#FFFFFF',
        'card_bg': '#FFFFFF',
        'input_bg': '#FFFFFF',
        'shadow': 'rgba(15, 23, 42, 0.08)',
    }
    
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
        """Applique les styles CSS - Style SIGB-CI"""
        self.setStyleSheet(f"""
            QWidget#formContainer {{
                background: transparent;
            }}
            
            /* En-tête */
            QFrame#header {{
                background: {self.COLORS['white']};
                border-bottom: 1px solid {self.COLORS['border']};
                padding: 16px 32px;
            }}
            
            QLabel#title {{
                font-size: 24px;
                font-weight: 700;
                color: {self.COLORS['text']};
                background: transparent;
                letter-spacing: -0.3px;
            }}
            QLabel#subtitle {{
                font-size: 14px;
                font-weight: 400;
                color: {self.COLORS['text_secondary']};
                background: transparent;
            }}
            QLabel#fieldLabel {{
                font-weight: 600;
                color: {self.COLORS['text']};
                font-size: 14px;
                background: transparent;
                padding-top: 4px;
            }}
            
            /* Champs de saisie - Style identique au login */
            QLineEdit, QComboBox {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: {self.COLORS['input_bg']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QLineEdit:focus, QComboBox:focus {{
                border-color: {self.COLORS['primary_light']};
                outline: none;
            }}
            QLineEdit[error="true"] {{
                border-color: {self.COLORS['danger']};
                background: #FEF2F2;
            }}
            
            QComboBox:hover {{
                border-color: {self.COLORS['primary_light']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
                background: transparent;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {self.COLORS['text_secondary']};
                margin-right: 10px;
            }}
            QComboBox QAbstractItemView {{
                background: {self.COLORS['white']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 4px;
            }}
            QComboBox QAbstractItemView::item {{
                padding: 8px 12px;
                border-radius: 8px;
                color: {self.COLORS['text']};
            }}
            QComboBox QAbstractItemView::item:hover {{
                background: #F1F5F9;
            }}
            QComboBox QAbstractItemView::item:selected {{
                background: #EEF2FF;
                color: {self.COLORS['primary']};
            }}
            
            /* Boutons */
            QPushButton#saveBtn {{
                background-color: {self.COLORS['success']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 32px;
                font-size: 15px;
                font-weight: 600;
                min-height: 48px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#saveBtn:hover {{
                background-color: #16A34A;
            }}
            QPushButton#saveBtn:pressed {{
                background-color: #15803D;
            }}
            
            QPushButton#cancelBtn {{
                background: #F1F5F9;
                color: {self.COLORS['text_secondary']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 14px;
                font-weight: 500;
                min-height: 48px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#cancelBtn:hover {{
                background: #E5E7EB;
                color: {self.COLORS['text']};
            }}
            
            QPushButton#generateBtn {{
                background: {self.COLORS['warning']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: 600;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#generateBtn:hover {{
                background: #D97706;
            }}
            QPushButton#generateBtn:pressed {{
                background: #B45309;
            }}
            
            /* Bouton retour */
            QPushButton#backBtn {{
                background: transparent;
                color: {self.COLORS['text_secondary']};
                border: none;
                padding: 8px 16px;
                font-weight: 500;
                font-size: 14px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#backBtn:hover {{
                color: {self.COLORS['primary']};
                background: #F1F5F9;
                border-radius: 8px;
            }}
            
            /* Checkbox */
            QCheckBox {{
                color: {self.COLORS['text']};
                font-size: 14px;
                font-weight: 500;
                spacing: 10px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border: 2px solid {self.COLORS['border']};
                border-radius: 6px;
                background: {self.COLORS['white']};
            }}
            QCheckBox::indicator:checked {{
                background: {self.COLORS['primary']};
                border-color: {self.COLORS['primary']};
            }}
            QCheckBox::indicator:hover {{
                border-color: {self.COLORS['primary_light']};
            }}
            
            /* Séparateur */
            QFrame#divider {{
                background: {self.COLORS['border']};
                border: none;
            }}
            
            /* Scroll Area */
            QScrollArea {{
                border: none;
                background: transparent;
            }}
            QScrollBar:vertical {{
                background: #F1F5F9;
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background: #CBD5E1;
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: #94A3B8;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            
            /* Messages d'information */
            QLabel#infoLabel {{
                color: {self.COLORS['text_light']};
                font-size: 12px;
                background: transparent;
            }}
        """)
    
    def setup_ui(self):
        """Configure l'interface du formulaire"""
        self.setObjectName("formContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # En-tête
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(32, 16, 32, 16)
        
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
        btn_back.setObjectName("backBtn")
        btn_back.clicked.connect(self.back_to_list.emit)
        header_layout.addWidget(btn_back)
        
        main_layout.addWidget(header)
        
        # Zone scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        scroll_layout.setContentsMargins(32, 24, 32, 32)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # === GRILLE FORMULAIRE ===
        form_group = QGroupBox("📋 Informations utilisateur")
        form_group.setStyleSheet(f"""
            QGroupBox {{
                font-weight: 600;
                color: {self.COLORS['text']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 16px;
                padding-top: 20px;
                margin-top: 8px;
                background: {self.COLORS['card_bg']};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 12px;
                background: {self.COLORS['card_bg']};
                font-size: 16px;
                color: {self.COLORS['text']};
            }}
        """)
        
        grid = QGridLayout(form_group)
        grid.setVerticalSpacing(14)
        grid.setHorizontalSpacing(24)
        grid.setContentsMargins(24, 20, 24, 24)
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
            
            self.input_password = PasswordLineEdit("••••••••")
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
        self.lbl_2fa_status.setStyleSheet(f"color: {self.COLORS['success']}; font-weight: 600; font-family: 'Segoe UI', Inter, sans-serif; background: transparent;")
        grid.addWidget(self.lbl_2fa_status, 4, 1)
        
        # Actif
        lbl_actif = QLabel("Statut du compte")
        lbl_actif.setObjectName("fieldLabel")
        grid.addWidget(lbl_actif, 5, 0)
        
        self.check_actif = QCheckBox("Compte actif")
        grid.addWidget(self.check_actif, 5, 1)
        
        scroll_layout.addWidget(form_group)
        
        # === BOUTONS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(14)
        btn_layout.addStretch()
        
        self.btn_cancel = QPushButton("Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.clicked.connect(self.back_to_list.emit)
        btn_layout.addWidget(self.btn_cancel)
        
        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.clicked.connect(self.save_user)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def generate_password(self):
        """Génère un mot de passe aléatoire"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        self.generated_password = ''.join(secrets.choice(alphabet) for _ in range(12))
        self.input_password.line_edit.setText(self.generated_password)
        self.input_password.line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
        
        MessageBox.information(
            self,
            "🔑 Mot de passe généré",
            f"Mot de passe: {self.generated_password}\n\n"
            "⚠️ Notez ce mot de passe ! L'utilisateur devra le changer à la première connexion."
        )
        self.input_password.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
    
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
            MessageBox.warning(
                self,
                "⚠️ Champs obligatoires",
                "Veuillez remplir les champs suivants:\n- " + "\n- ".join(errors)
            )
            return
        
        # Vérifier si l'email existe déjà
        existing = db.execute_one(
            "SELECT id FROM utilisateurs WHERE email = %s AND id != %s",
            (email, self.user_data.get('id', 0) if self.user_data else 0)
        )
        if existing:
            MessageBox.warning(
                self,
                "Email existant",
                "Cet email est déjà utilisé par un autre utilisateur."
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
                
                MessageBox.information(self, "✅ Succès", "Utilisateur modifié avec succès !")
            else:
                # Nouvel utilisateur
                password = self.input_password.text().strip()
                if not password:
                    MessageBox.warning(self, "⚠️ Mot de passe", "Veuillez saisir un mot de passe.")
                    return
                
                if len(password) < 8:
                    MessageBox.warning(self, "⚠️ Mot de passe", "Le mot de passe doit contenir au moins 8 caractères.")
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
                
                MessageBox.information(
                    self,
                    "✅ Succès",
                    f"Utilisateur {nom} créé avec succès !\n\n"
                    f"📧 Email: {email}\n"
                    f"🔑 Mot de passe: {password}\n\n"
                    "⚠️ L'utilisateur devra changer son mot de passe à la première connexion."
                )
            
            self.user_saved.emit()
            self.back_to_list.emit()
            
        except Exception as e:
            MessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}")