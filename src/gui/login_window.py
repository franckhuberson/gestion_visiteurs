"""
Fenêtre de connexion - SIGB-CI Gestion des Clients
"""
import sys
import os
import random
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Forcer l'encodage UTF-8 pour la console
if sys.platform == 'win32':
    # CORRECTION ICI : Vérification que sys.stdout n'est pas None avant de le reconfigurer
    if sys.stdout is not None:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace') # type: ignore

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame,
    QDialog, QCheckBox
)
from PySide6.QtCore import Qt

# Charger les variables d'environnement
load_dotenv()

# Ajouter le chemin du projet au PYTHONPATH
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.database.connexion import db
from src.security.hashing import hash_password, verify_password
from src.security.auth import auth  # Importer auth

from src.utils.app_container import ApplicationContainer
from src.gui.style import get_app_theme


class PasswordLineEdit(QWidget):
    """Champ de mot de passe avec bouton pour afficher/masquer"""

    COLORS = get_app_theme()
    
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
        self.line_edit.setStyleSheet(f"""
            QLineEdit#inputField {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: {self.COLORS['white']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QLineEdit#inputField:focus {{
                border-color: {self.COLORS['primary']};
                background: {self.COLORS['white']};
            }}
            QLineEdit#inputField[error="true"] {{
                border-color: {self.COLORS['warning']};
                background: {self.COLORS['warning_soft']};
            }}
        """)
        layout.addWidget(self.line_edit)
        
        self.toggle_button = QPushButton("👁")
        self.toggle_button.setFixedSize(32, 32)
        self.toggle_button.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                color: {self.COLORS['text_secondary']};
                font-size: 20px;
                padding: 0px;
            }}
            QPushButton:hover {{
                color: {self.COLORS['primary_light']};
                background: transparent;
            }}
            QPushButton:pressed {{
                color: {self.COLORS['primary']};
                background: transparent;
            }}
        """)
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.clicked.connect(self.toggle_password_visibility)
        layout.addWidget(self.toggle_button)
    
    def toggle_password_visibility(self):
        self.password_visible = not self.password_visible
        if self.password_visible:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_button.setText("🙈")
            self.toggle_button.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    border: none;
                    color: {self.COLORS['primary_light']};
                    font-size: 20px;
                    padding: 0px;
                }}
                QPushButton:hover {{
                    color: {self.COLORS['primary']};
                    background: transparent;
                }}
            """)
        else:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_button.setText("👁")
            self.toggle_button.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    border: none;
                    color: {self.COLORS['text_secondary']};
                    font-size: 20px;
                    padding: 0px;
                }}
                QPushButton:hover {{
                    color: {self.COLORS['primary_light']};
                    background: transparent;
                }}
                QPushButton:pressed {{
                    color: {self.COLORS['primary']};
                    background: transparent;
                }}
            """)
    
    def text(self):
        return self.line_edit.text()
    
    def clear(self):
        self.line_edit.clear()
    
    def setProperty(self, name, value): # type: ignore
        self.line_edit.setProperty(name, value)
    
    def style(self):
        return self.line_edit.style()
    
    def setPlaceholderText(self, text):
        self.line_edit.setPlaceholderText(text)
    
    def setFocus(self): # type: ignore
        self.line_edit.setFocus()
    
    def returnPressed(self):
        return self.line_edit.returnPressed


class LoginWindow(QMainWindow):
    """Fenêtre de connexion - Style SIGB-CI"""

    COLORS = get_app_theme()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1100, 700)
        self.resize(1100, 700)
        
        self.user_id = None
        self.reset_code = None
        self.reset_email = None
        self.main_window = None
        
        # Afficher les infos SMTP pour debug
        self.debug_smtp_config()
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
    
    def debug_smtp_config(self):
        """Affiche la configuration SMTP pour le debug"""
        smtp_host = os.getenv('SMTP_HOST')
        smtp_port = os.getenv('SMTP_PORT')
        smtp_user = os.getenv('SMTP_USER')
        smtp_password = os.getenv('SMTP_PASSWORD')
        
        print("=" * 50)
        print(">> CONFIGURATION SMTP")
        print("=" * 50)
        print(f"SMTP_HOST: {smtp_host}")
        print(f"SMTP_PORT: {smtp_port}")
        print(f"SMTP_USER: {smtp_user}")
        print(f"SMTP_PASSWORD: {'*' * len(smtp_password) if smtp_password else 'NON DEFINI'}")
        print("=" * 50)
        
        if not all([smtp_host, smtp_port, smtp_user, smtp_password]):
            print("!! ATTENTION: Configuration SMTP incomplete !")
        else:
            print(">> Configuration SMTP complete")
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def apply_styles(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                background: {self.COLORS['bg']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            
            QFrame#leftPanel {{
                background: {self.COLORS['white']};
                border-right: 1px solid {self.COLORS['border']};
                border-top-left-radius: 24px;
                border-bottom-left-radius: 24px;
            }}
            
            QFrame#rightPanel {{
                background: {self.COLORS['white']};
                border-top-right-radius: 24px;
                border-bottom-right-radius: 24px;
            }}
            
            QLabel#welcomeTitle {{
                font-size: 28px;
                font-weight: 700;
                color: {self.COLORS['text']};
                background: transparent;
                letter-spacing: 0.5px;
            }}
            QLabel#welcomeSubtitle {{
                font-size: 14px;
                font-weight: 400;
                color: {self.COLORS['text_secondary']};
                background: transparent;
            }}
            
            QLabel#securityTitle {{
                font-size: 14px;
                font-weight: 600;
                color: {self.COLORS['text']};
                background: transparent;
                letter-spacing: 0.5px;
            }}
            QLabel#securityItem {{
                color: {self.COLORS['text_secondary']};
                font-size: 13px;
                padding: 6px 0;
                background: transparent;
            }}
            
            QLabel#formTitle {{
                font-size: 28px;
                font-weight: 700;
                color: {self.COLORS['text']};
                background: transparent;
            }}
            QLabel#formSubtitle {{
                font-size: 14px;
                font-weight: 400;
                color: {self.COLORS['text_secondary']};
                background: transparent;
            }}
            
            QLabel#fieldLabel {{
                font-weight: 600;
                color: #374151;
                font-size: 14px;
                background: transparent;
                padding-top: 8px;
            }}
            
            QLineEdit#inputField {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: {self.COLORS['white']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QLineEdit#inputField:focus {{
                border-color: {self.COLORS['primary']};
                background: {self.COLORS['white']};
            }}
            QLineEdit#inputField[error="true"] {{
                border-color: {self.COLORS['warning']};
                background: {self.COLORS['warning_soft']};
            }}
            
            QPushButton#loginBtn {{
                background: {self.COLORS['primary']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 14px;
                font-weight: 600;
                min-height: 44px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#loginBtn:hover {{
                background: {self.COLORS['primary_light']};
            }}
            QPushButton#loginBtn:pressed {{
                background: {self.COLORS['primary_dark']};
            }}
            
            QPushButton#linkBtn {{
                background: transparent;
                color: {self.COLORS['text_secondary']};
                border: none;
                font-size: 14px;
                font-weight: 500;
                padding: 8px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#linkBtn:hover {{
                color: {self.COLORS['primary']};
            }}
            
            QCheckBox {{
                color: #374151;
                font-size: 14px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 2px solid {self.COLORS['text_secondary']};
                background: {self.COLORS['white']};
            }}
            QCheckBox::indicator:checked {{
                background: {self.COLORS['primary']};
                border-color: {self.COLORS['primary']};
            }}
            
            QLabel#errorLabel {{
                color: {self.COLORS['warning']};
                font-size: 14px;
                background: {self.COLORS['warning_soft']};
                padding: 8px 12px;
                border-radius: 8px;
                border: 1px solid {self.COLORS['warning']};
            }}
        """)
    
    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === PANEL GAUCHE ===
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")
        left_panel.setMinimumWidth(400)
        left_panel.setMaximumWidth(480)
        
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(50, 60, 50, 50)
        left_layout.setSpacing(20)
        
        logo = QLabel("🏦")
        logo.setStyleSheet("font-size: 64px; background: transparent;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(logo)
        
        title = QLabel("SIGB-CI")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)
        
        subtitle = QLabel("Systeme Integre de Gestion")
        subtitle.setObjectName("welcomeSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(subtitle)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: #E5E7EB; border: none;")
        left_layout.addWidget(sep)
        left_layout.addSpacing(10)
        
        security_title = QLabel("Securite & Performance")
        security_title.setObjectName("securityTitle")
        security_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(security_title)
        
        features = [
            ("Securise", "Donnees protegees"),
            ("Performant", "Gestion optimisee"),
            ("Fiable", "Sauvegardes automatiques")
        ]
        
        for icon, text in features:
            lbl = QLabel(f"{icon}  {text}")
            lbl.setObjectName("securityItem")
            left_layout.addWidget(lbl)
        
        left_layout.addSpacing(10)
        
        quote = QLabel('"Votre confiance, notre priorite"')
        quote.setStyleSheet("""
            color: #111827;
            font-size: 16px;
            font-weight: 500;
            font-style: italic;
            background: transparent;
            padding: 16px 0;
            border-top: 1px solid #E5E7EB;
            border-bottom: 1px solid #E5E7EB;
        """)
        quote.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(quote)
        
        left_layout.addStretch()
        
        version = QLabel("Version 1.0.0")
        version.setStyleSheet("""
            color: #9CA3AF;
            font-size: 12px;
            background: transparent;
        """)
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(version)
        
        # === PANEL DROIT ===
        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")
        
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(60, 60, 60, 50)
        right_layout.setSpacing(16)
        
        form_title = QLabel("Bienvenue !")
        form_title.setObjectName("formTitle")
        right_layout.addWidget(form_title)
        
        form_subtitle = QLabel("Connectez-vous a votre espace")
        form_subtitle.setObjectName("formSubtitle")
        right_layout.addWidget(form_subtitle)
        
        right_layout.addSpacing(20)
        
        lbl_email = QLabel("Nom d'utilisateur")
        lbl_email.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_email)
        
        self.input_email = QLineEdit()
        self.input_email.setObjectName("inputField")
        self.input_email.setPlaceholderText("Entrez votre nom d'utilisateur")
        self.input_email.setMinimumHeight(48)
        right_layout.addWidget(self.input_email)
        
        lbl_password = QLabel("Mot de passe")
        lbl_password.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_password)
        
        self.input_password = PasswordLineEdit("Entrez votre mot de passe")
        right_layout.addWidget(self.input_password)
        
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("errorLabel")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        right_layout.addWidget(self.lbl_error)
        
        options_layout = QHBoxLayout()
        options_layout.setSpacing(0)
        options_layout.addStretch()
        
        self.btn_forgot = QPushButton("Mot de passe oublie ?")
        self.btn_forgot.setObjectName("linkBtn")
        self.btn_forgot.clicked.connect(self.open_reset_password_dialog)
        options_layout.addWidget(self.btn_forgot)
        
        right_layout.addLayout(options_layout)
        
        right_layout.addSpacing(8)
        
        self.btn_login = QPushButton("Se connecter")
        self.btn_login.setObjectName("loginBtn")
        self.btn_login.setFixedSize(180, 44)
        self.btn_login.clicked.connect(self.handle_login)
        right_layout.addWidget(self.btn_login)
        
        right_layout.addStretch()
        
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        
        self.input_email.returnPressed.connect(self.handle_login)
        self.input_password.line_edit.returnPressed.connect(self.handle_login)
        
        self.input_email.setFocus()
    
    def handle_login(self):
        try:
            email = self.input_email.text().strip()
            password = self.input_password.text().strip()
            
            self.lbl_error.setVisible(False)
            self.input_email.setProperty("error", False)
            self.input_password.setProperty("error", False)
            self.style().polish(self.input_email)
            self.style().polish(self.input_password)
            
            if not email or not password:
                self.show_error("Veuillez remplir tous les champs")
                return
            
            # === UTILISER auth.login() POUR L'AUTHENTIFICATION ===
            result = auth.login(email, password)
            
            if not result['success']:
                self.show_error(result['message'])
                return
            
            # Vérifier si un changement de mot de passe est requis
            if result.get('requires_password_change', False):
                QMessageBox.information(
                    self,
                    "Mot de passe expiré",
                    "Vous devez changer votre mot de passe pour continuer.",
                    QMessageBox.StandardButton.Ok
                )
                # TODO: Ouvrir la page de changement de mot de passe
            
            print(f"Connexion reussie pour {email}")
            print(f"[INFO] Utilisateur connecté: {auth.current_user.email if auth.current_user else 'Inconnu'}")
            
            # Ouvrir la fenêtre principale avant de fermer la fenêtre de login
            parent_window = self.parent()
            if parent_window and isinstance(parent_window, ApplicationContainer):
                parent_window.show_main_window()
            else:
                # Fallback si on est en mode développement
                try:
                    from src.gui.main_window import MainWindow
                    main_window = MainWindow()
                    main_window.show()
                    main_window.raise_()
                    main_window.activateWindow()
                except Exception:
                    pass
            
            self.hide()
            self.deleteLater()
                    
        except Exception as e:
            print(f"Erreur lors de la connexion: {e}")
            import traceback
            traceback.print_exc()
            self.show_error(f"Erreur: {str(e)}")
    
    def show_error(self, message: str):
        self.lbl_error.setText(f"! {message}")
        self.lbl_error.setVisible(True)
    
    def open_reset_password_dialog(self):
        dialog = ResetPasswordDialog(self)
        dialog.exec()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        super().keyPressEvent(event)


class ResetPasswordDialog(QDialog):
    """Dialogue de récupération de mot de passe"""

    COLORS = get_app_theme()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.reset_code = None
        self.reset_email = None
        self.attempts = 0
        
        self.setWindowTitle("Recuperation de mot de passe")
        self.setFixedSize(520, 580)
        self.setModal(True)
        
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowCloseButtonHint |
            Qt.WindowType.WindowMinimizeButtonHint |
            Qt.WindowType.WindowMaximizeButtonHint
        )
        
        self.setup_ui()
        self.center_window()
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_ui(self):
        self.setStyleSheet(f"""
            QDialog {{
                background: {self.COLORS['white']};
                border-radius: 16px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QLabel#title {{
                font-size: 24px;
                font-weight: 700;
                color: {self.COLORS['text']};
            }}
            QLabel#info {{
                color: {self.COLORS['text_secondary']};
                font-size: 14px;
            }}
            QLabel#label {{
                font-weight: 600;
                color: #374151;
                font-size: 14px;
            }}
            QLineEdit {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: {self.COLORS['white']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QLineEdit:focus {{
                border-color: {self.COLORS['primary']};
            }}
            QLineEdit[error="true"] {{
                border-color: {self.COLORS['warning']};
                background: {self.COLORS['warning_soft']};
            }}
            QPushButton#cancelBtn {{
                background: {self.COLORS['bg']};
                color: #374151;
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px;
                font-weight: 600;
                min-height: 48px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#cancelBtn:hover {{
                background: {self.COLORS['surface_hover']};
            }}
            QPushButton#sendBtn {{
                background: {self.COLORS['primary']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 12px;
                font-weight: 600;
                min-height: 48px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#sendBtn:hover {{
                background: {self.COLORS['primary_light']};
            }}
            QPushButton#sendBtn:disabled {{
                background: #94A3B8;
            }}
            QLabel#error {{
                color: {self.COLORS['warning']};
                font-size: 14px;
                background: {self.COLORS['warning_soft']};
                padding: 8px 12px;
                border-radius: 8px;
                border: 1px solid {self.COLORS['warning']};
            }}
            QFrame#codeFrame {{
                background: {self.COLORS['bg']};
                border-radius: 12px;
                padding: 16px;
            }}
            QLabel#codeLabel {{
                font-size: 24px;
                font-weight: 700;
                color: {self.COLORS['primary']};
                background: transparent;
                letter-spacing: 4px;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(20)
        
        title = QLabel("Recuperation")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        info = QLabel("Entrez votre adresse email pour recevoir un code de recuperation.")
        info.setObjectName("info")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        layout.addWidget(info)
        
        # Etape 1: Email
        self.step_email_widget = QWidget()
        step_email_layout = QVBoxLayout(self.step_email_widget)
        step_email_layout.setSpacing(8)
        
        lbl_email = QLabel("Adresse email")
        lbl_email.setObjectName("label")
        step_email_layout.addWidget(lbl_email)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("exemple@gmail.com")
        self.input_email.setMinimumHeight(48)
        step_email_layout.addWidget(self.input_email)
        
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("error")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        step_email_layout.addWidget(self.lbl_error)
        
        btn_send = QPushButton("Envoyer le code")
        btn_send.setObjectName("sendBtn")
        btn_send.clicked.connect(self.send_reset_code)
        step_email_layout.addWidget(btn_send)
        
        layout.addWidget(self.step_email_widget)
        
        # Etape 2: Code + Nouveau mot de passe
        self.step_code_widget = QWidget()
        self.step_code_widget.setVisible(False)
        step_code_layout = QVBoxLayout(self.step_code_widget)
        step_code_layout.setSpacing(8)
        
        code_frame = QFrame()
        code_frame.setObjectName("codeFrame")
        code_layout = QVBoxLayout(code_frame)
        code_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.lbl_code_display = QLabel("")
        self.lbl_code_display.setObjectName("codeLabel")
        self.lbl_code_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_code_display.setVisible(False)
        code_layout.addWidget(self.lbl_code_display)
        
        step_code_layout.addWidget(code_frame)
        
        lbl_code_input = QLabel("Entrez le code recu")
        lbl_code_input.setObjectName("label")
        step_code_layout.addWidget(lbl_code_input)
        
        self.input_code = QLineEdit()
        self.input_code.setPlaceholderText("Entrez le code a 6 chiffres")
        self.input_code.setMaxLength(6)
        self.input_code.setMinimumHeight(48)
        step_code_layout.addWidget(self.input_code)
        
        lbl_new = QLabel("Nouveau mot de passe")
        lbl_new.setObjectName("label")
        step_code_layout.addWidget(lbl_new)
        
        self.input_new_password = PasswordLineEdit("Minimum 8 caracteres")
        step_code_layout.addWidget(self.input_new_password)
        
        lbl_confirm = QLabel("Confirmer le mot de passe")
        lbl_confirm.setObjectName("label")
        step_code_layout.addWidget(lbl_confirm)
        
        self.input_confirm = PasswordLineEdit("Confirmez le mot de passe")
        step_code_layout.addWidget(self.input_confirm)
        
        self.lbl_code_error = QLabel("")
        self.lbl_code_error.setObjectName("error")
        self.lbl_code_error.setVisible(False)
        self.lbl_code_error.setWordWrap(True)
        step_code_layout.addWidget(self.lbl_code_error)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        btn_retry = QPushButton("Retour")
        btn_retry.setObjectName("cancelBtn")
        btn_retry.clicked.connect(self.go_back)
        
        btn_reset = QPushButton("Reinitialiser")
        btn_reset.setObjectName("sendBtn")
        btn_reset.clicked.connect(self.reset_password)
        
        btn_layout.addWidget(btn_retry)
        btn_layout.addWidget(btn_reset)
        step_code_layout.addLayout(btn_layout)
        
        layout.addWidget(self.step_code_widget)
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.setObjectName("cancelBtn")
        btn_cancel.clicked.connect(self.reject)
        layout.addWidget(btn_cancel)
        
        self.input_email.returnPressed.connect(btn_send.click)
        self.input_code.returnPressed.connect(btn_reset.click)
    
    def send_reset_code(self):
        """Envoie le code de récupération par email avec gestion d'erreur professionnelle"""
        email = self.input_email.text().strip()
        
        self.lbl_error.setVisible(False)
        self.input_email.setProperty("error", False)
        self.style().polish(self.input_email)
        
        if not email:
            self.lbl_error.setText("Veuillez entrer votre adresse email")
            self.lbl_error.setVisible(True)
            return
        
        # 1. Vérifier si l'email existe dans la base
        user = db.execute_one("SELECT id, email FROM utilisateurs WHERE email = %s", (email,))
        
        # SÉCURITÉ : On ne dit pas "Email inconnu", on dit "Si le compte existe, un email a été envoyé".
        if not user:
            QMessageBox.information(
                self,
                "Vérification",
                "Si cette adresse email est associée à un compte, un code de récupération vous a été envoyé.\n\nVeuillez vérifier votre boîte de réception."
            )
            return
        
        # Générer un code à 6 chiffres
        self.reset_code = ''.join(random.choices(string.digits, k=6))
        self.reset_email = email
        
        # 2. Envoyer l'email (avec gestion des erreurs)
        success = self.send_reset_email(email, self.reset_code)
        
        if success:
            self.step_email_widget.setVisible(False)
            self.step_code_widget.setVisible(True)
            QMessageBox.information(
                self,
                "Code envoyé",
                f"Un code de récupération a été envoyé à {email}.\nVeuillez vérifier votre boîte de réception (pensez à vérifier les spams).",
                QMessageBox.StandardButton.Ok
            )
            self.input_code.setFocus()
        else:
            # 3. En cas d'échec, on ne montre JAMAIS le code. On demande juste de réessayer.
            QMessageBox.critical(
                self,
                "Erreur d'envoi",
                "Impossible d'envoyer l'email pour le moment. Veuillez réessayer dans quelques minutes.\n\nSi le problème persiste, contactez le support technique.",
                QMessageBox.StandardButton.Ok
            )
    
    def send_reset_email(self, email, code):
        """Envoie l'email avec le code de récupération avec Timeout sécurisé"""
        try:
            smtp_host = os.getenv('SMTP_HOST')
            smtp_port = int(os.getenv('SMTP_PORT', 587))
            sender_email = os.getenv('SMTP_USER')
            sender_password = os.getenv('SMTP_PASSWORD')
            
            if not smtp_host or not sender_email or not sender_password:
                return False
            
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = email
            msg['Subject'] = "Récupération de mot de passe - SIGB-CI"
            
            body = f"""
Bonjour,

Vous avez demandé la réinitialisation de votre mot de passe pour l'application SIGB-CI.

Votre code de récupération : {code}

Ce code est valable 10 minutes.

Si vous n'êtes pas à l'origine de cette demande, ignorez cet email.

---
SIGB-CI - Système Intégré de Gestion Bancaire
Côte d'Ivoire
"""
            msg.attach(MIMEText(body, 'plain'))
            
            # Envoi avec Timeout de 10 secondes
            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.set_debuglevel(1)
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            print(f"Email envoyé avec succès à {email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            return False
        except smtplib.SMTPException:
            return False
        except (ConnectionError, TimeoutError):
            return False
        except Exception:
            return False
    
    def reset_password(self):
        """Réinitialise le mot de passe avec le code"""
        code = self.input_code.text().strip()
        new_password = self.input_new_password.text().strip()
        confirm = self.input_confirm.text().strip()
        
        self.lbl_code_error.setVisible(False)
        self.input_code.setProperty("error", False)
        self.input_new_password.setProperty("error", False)
        self.input_confirm.setProperty("error", False)
        self.style().polish(self.input_code)
        self.style().polish(self.input_new_password)
        self.style().polish(self.input_confirm)
        
        if code != self.reset_code:
            self.lbl_code_error.setText("Code incorrect")
            self.lbl_code_error.setVisible(True)
            self.input_code.setProperty("error", True)
            self.style().polish(self.input_code)
            self.attempts += 1
            
            if self.attempts >= 3:
                QMessageBox.warning(
                    self,
                    "Trop de tentatives",
                    "Vous avez effectué trop de tentatives.\n\n"
                    "Veuillez recommencer la procédure.",
                    QMessageBox.StandardButton.Ok
                )
                self.go_back()
            return
        
        if len(new_password) < 8:
            self.lbl_code_error.setText("Le mot de passe doit contenir au moins 8 caracteres")
            self.lbl_code_error.setVisible(True)
            self.input_new_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            return
        
        if new_password != confirm:
            self.lbl_code_error.setText("Les mots de passe ne correspondent pas")
            self.lbl_code_error.setVisible(True)
            self.input_new_password.setProperty("error", True)
            self.input_confirm.setProperty("error", True)
            self.style().polish(self.input_new_password)
            self.style().polish(self.input_confirm)
            return
        
        try:
            hashed = hash_password(new_password)
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s WHERE email = %s",
                (hashed, self.reset_email)
            )
            
            QMessageBox.information(
                self,
                "Succes",
                "Votre mot de passe a été réinitialisé avec succès !\n\n"
                "Vous pouvez maintenant vous connecter avec votre nouveau mot de passe.",
                QMessageBox.StandardButton.Ok
            )
            
            self.accept()
            
        except Exception as e:
            self.lbl_code_error.setText(f"Erreur: {str(e)}")
            self.lbl_code_error.setVisible(True)
    
    def go_back(self):
        self.step_email_widget.setVisible(True)
        self.step_code_widget.setVisible(False)
        self.input_code.clear()
        self.input_new_password.clear()
        self.input_confirm.clear()
        self.lbl_code_error.setVisible(False)
        self.attempts = 0
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.reject()
        super().keyPressEvent(event)


def run_login():
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    return window


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())
