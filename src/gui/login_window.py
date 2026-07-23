"""
Fenêtre de connexion - SIGB-CI Gestion des Clients
Version simplifiée - Un seul utilisateur
"""
import sys
import os
import random
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame,
    QDialog
)
from PySide6.QtCore import Qt

# Charger les variables d'environnement
load_dotenv()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.hashing import hash_password, verify_password


class PasswordLineEdit(QWidget):
    """Champ de mot de passe avec bouton pour afficher/masquer"""
    
    def __init__(self, placeholder="", parent=None):
        super().__init__(parent)
        self.password_visible = False
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        self.line_edit = QLineEdit()
        self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.line_edit.setPlaceholderText(placeholder)
        self.line_edit.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 12px;
                min-height: 44px;
                background: white;
                color: #0F172A;
                border-top-right-radius: 0;
                border-bottom-right-radius: 0;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
        """)
        layout.addWidget(self.line_edit)
        
        self.toggle_button = QPushButton("👁")
        self.toggle_button.setFixedSize(44, 44)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background: white;
                border: 2px solid #E2E8F0;
                border-left: none;
                border-radius: 0 10px 10px 0;
                color: #94A3B8;
                font-size: 18px;
            }
            QPushButton:hover {
                background: #F8FAFC;
                color: #4F46E5;
                border-color: #4F46E5;
                border-left: none;
            }
            QPushButton:pressed {
                background: #F1F5F9;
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
                    background: #EEF2FF;
                    border: 2px solid #4F46E5;
                    border-left: none;
                    border-radius: 0 10px 10px 0;
                    color: #4F46E5;
                    font-size: 18px;
                }
                QPushButton:hover {
                    background: #E0E7FF;
                }
            """)
        else:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_button.setText("👁")
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: white;
                    border: 2px solid #E2E8F0;
                    border-left: none;
                    border-radius: 0 10px 10px 0;
                    color: #94A3B8;
                    font-size: 18px;
                }
                QPushButton:hover {
                    background: #F8FAFC;
                    color: #4F46E5;
                    border-color: #4F46E5;
                    border-left: none;
                }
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
    """Fenêtre de connexion simplifiée - Un seul utilisateur"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1000, 650)
        
        self.user_id = None
        self.reset_code = None
        self.reset_email = None
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
        
        self.main_window = None
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        self.resize(1000, 650)
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background: #F1F5F9; }
            
            QFrame#leftPanel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0F172A, stop:1 #1E293B);
                border-top-left-radius: 24px;
                border-bottom-left-radius: 24px;
            }
            QFrame#rightPanel {
                background: white;
                border-top-right-radius: 24px;
                border-bottom-right-radius: 24px;
            }
            QLabel#welcomeTitle {
                font-size: 20px;
                font-weight: 700;
                color: white;
                background: transparent;
            }
            QLabel#welcomeSubtitle {
                font-size: 14px;
                color: #94A3B8;
                background: transparent;
            }
            QLabel#featureItem {
                color: #CBD5E1;
                font-size: 12px;
                padding: 8px 0;
                background: transparent;
            }
            QLabel#formTitle {
                font-size: 20px;
                font-weight: 700;
                color: #0F172A;
                background: transparent;
            }
            QLabel#formSubtitle {
                font-size: 12px;
                color: #64748B;
                background: transparent;
            }
            QLabel#fieldLabel {
                font-weight: 600;
                color: #334155;
                font-size: 12px;
                background: transparent;
                padding-top: 5px;
            }
            QPushButton#loginBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 14px;
                font-size: 15px;
                font-weight: 600;
                min-height: 48px;
            }
            QPushButton#loginBtn:hover { background: #4338CA; }
            QPushButton#resetBtn {
                background: transparent;
                color: #64748B;
                border: none;
                font-size: 12px;
                padding: 2px;
            }
            QPushButton#resetBtn:hover { color: #4F46E5; }
            QLabel#errorLabel {
                color: #EF4444;
                font-size: 12px;
                background: #FEF2F2;
                padding: 5px 6px;
                border-radius: 8px;
            }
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
        left_panel.setMinimumWidth(380)
        left_panel.setMaximumWidth(450)
        
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(50, 60, 50, 60)
        left_layout.setSpacing(16)
        
        logo = QLabel("🏢")
        logo.setStyleSheet("font-size: 56px; background: transparent;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(logo)
        
        title = QLabel("SIGB-CI")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)
        
        subtitle = QLabel("Gestion des Clients")
        subtitle.setObjectName("welcomeSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(subtitle)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: #334155; border: none;")
        left_layout.addWidget(sep)
        left_layout.addSpacing(10)
        
        features = [
            ("👥", "Enregistrement rapide des clients"),
            ("📋", "Gestion des demandes"),
            ("📊", "Suivi et statistiques")
        ]
        
        for icon, text in features:
            lbl = QLabel(f"{icon}  {text}")
            lbl.setObjectName("featureItem")
            left_layout.addWidget(lbl)
        
        left_layout.addStretch()
        
        version = QLabel("Version 1.0.0")
        version.setStyleSheet("color: #475569; font-size: 12px; background: transparent;")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(version)
        
        # === PANEL DROIT ===
        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")
        
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(60, 50, 60, 50)
        right_layout.setSpacing(20)
        
        form_title = QLabel("🔐 Connexion")
        form_title.setObjectName("formTitle")
        right_layout.addWidget(form_title)
        
        form_subtitle = QLabel("Entrez vos identifiants pour accéder à l'application")
        form_subtitle.setObjectName("formSubtitle")
        right_layout.addWidget(form_subtitle)
        
        right_layout.addSpacing(15)
        
        lbl_email = QLabel("📧 Email")
        lbl_email.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_email)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("exemple@gmail.com")
        self.input_email.setMinimumHeight(44)
        self.input_email.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 12px;
                min-height: 44px;
                background: white;
                color: #0F172A;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
        """)
        right_layout.addWidget(self.input_email)
        
        lbl_password = QLabel("🔑 Mot de passe")
        lbl_password.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_password)
        
        self.input_password = PasswordLineEdit("••••••••")
        right_layout.addWidget(self.input_password)
        
        # Message d'erreur
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("errorLabel")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        right_layout.addWidget(self.lbl_error)
        
        # Bouton connexion
        self.btn_login = QPushButton("🔑 Se connecter")
        self.btn_login.setObjectName("loginBtn")
        self.btn_login.clicked.connect(self.handle_login)
        right_layout.addWidget(self.btn_login)
        
        # Lien mot de passe oublié
        forgot_layout = QHBoxLayout()
        forgot_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.btn_forgot = QPushButton("💡 Mot de passe oublié ?")
        self.btn_forgot.setObjectName("resetBtn")
        self.btn_forgot.clicked.connect(self.open_reset_password_dialog)
        forgot_layout.addWidget(self.btn_forgot)
        
        right_layout.addLayout(forgot_layout)
        
        right_layout.addStretch()
        
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        
        # Connexion Enter
        self.input_email.returnPressed.connect(self.handle_login)
        self.input_password.line_edit.returnPressed.connect(self.handle_login)
        
        self.input_email.setFocus()
    
    def handle_login(self):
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
        
        # Vérifier si un utilisateur existe
        user = db.execute_one("SELECT id, email, mot_de_passe_hash, nom FROM utilisateurs LIMIT 1")
        
        if not user:
            self.show_error("Aucun compte trouvé. Veuillez contacter l'administrateur.")
            return
        
        # Vérifier les identifiants
        if email != user['email']:
            self.show_error("Email incorrect")
            self.input_email.setProperty("error", True)
            self.style().polish(self.input_email)
            return
        
        if not verify_password(password, user['mot_de_passe_hash']):
            self.show_error("Mot de passe incorrect")
            self.input_password.setProperty("error", True)
            self.style().polish(self.input_password)
            return
        
        # Stocker l'utilisateur connecté
        self.user_id = user['id']
        self.logged_user = user
        
        self.close()
        from gui.main_window import MainWindow
        self.main_window = MainWindow()
        self.main_window.show()
    
    def show_error(self, message: str):
        self.lbl_error.setText(message)
        self.lbl_error.setVisible(True)
    
    def open_reset_password_dialog(self):
        """Ouvre le dialogue de récupération de mot de passe"""
        dialog = ResetPasswordDialog(self)
        dialog.exec()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        super().keyPressEvent(event)


class ResetPasswordDialog(QDialog):
    """Dialogue de récupération de mot de passe"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.reset_code = None
        self.reset_email = None
        self.attempts = 0
        
        self.setWindowTitle("🔑 Récupération de mot de passe")
        self.setMinimumSize(480, 520)
        self.setModal(True)
        self.setup_ui()
        self.center_window()
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        self.resize(480, 520)
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_ui(self):
        self.setStyleSheet("""
            QDialog {
                background: white;
                border-radius: 16px;
            }
            QLabel#title {
                font-size: 20px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#info {
                color: #64748B;
                font-size: 12px;
            }
            QLabel#label {
                font-weight: 600;
                color: #334155;
                font-size: 12px;
            }
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 6px 8px;
                font-size: 12px;
                min-height: 25px;
                background: white;
                color: #0F172A;
            }
            QLineEdit:focus { border-color: #4F46E5; }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
            QPushButton#cancelBtn {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 10px;
                padding: 6px;
                font-weight: 600;
                min-height: 25px;
            }
            QPushButton#cancelBtn:hover { background: #E2E8F0; }
            QPushButton#sendBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 6px;
                font-weight: 600;
                min-height: 25px;
            }
            QPushButton#sendBtn:hover { background: #4338CA; }
            QPushButton#sendBtn:disabled {
                background: #94A3B8;
            }
            QLabel#error {
                color: #EF4444;
                font-size: 12px;
                background: #FEF2F2;
                padding: 5px;
                border-radius: 8px;
            }
            QFrame#codeFrame {
                background: #F1F5F9;
                border-radius: 10px;
                padding: 10px;
            }
            QLabel#codeLabel {
                font-size: 20px;
                font-weight: 700;
                color: #4F46E5;
                background: transparent;
                letter-spacing: 2px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(18)
        
        title = QLabel("🔑 Récupération de mot de passe")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        info = QLabel("Entrez votre adresse email pour recevoir un code de récupération.")
        info.setObjectName("info")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        layout.addWidget(info)
        
        # Étape 1: Email
        self.step_email_widget = QWidget()
        step_email_layout = QVBoxLayout(self.step_email_widget)
        step_email_layout.setSpacing(6)
        
        lbl_email = QLabel("📧 Adresse email")
        lbl_email.setObjectName("label")
        step_email_layout.addWidget(lbl_email)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("exemple@gmail.com")
        self.input_email.setMinimumHeight(25)
        step_email_layout.addWidget(self.input_email)
        
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("error")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        step_email_layout.addWidget(self.lbl_error)
        
        btn_send = QPushButton("📨 Envoyer le code")
        btn_send.setObjectName("sendBtn")
        btn_send.clicked.connect(self.send_reset_code)
        step_email_layout.addWidget(btn_send)
        
        layout.addWidget(self.step_email_widget)
        
        # Étape 2: Code + Nouveau mot de passe
        self.step_code_widget = QWidget()
        self.step_code_widget.setVisible(False)
        step_code_layout = QVBoxLayout(self.step_code_widget)
        step_code_layout.setSpacing(6)
        
        # Code reçu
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
        
        lbl_code_input = QLabel("📝 Entrez le code reçu")
        lbl_code_input.setObjectName("label")
        step_code_layout.addWidget(lbl_code_input)
        
        self.input_code = QLineEdit()
        self.input_code.setPlaceholderText("Entrez le code à 6 chiffres")
        self.input_code.setMaxLength(6)
        self.input_code.setMinimumHeight(25)
        step_code_layout.addWidget(self.input_code)
        
        lbl_new = QLabel("📌 Nouveau mot de passe")
        lbl_new.setObjectName("label")
        step_code_layout.addWidget(lbl_new)
        
        self.input_new_password = PasswordLineEdit("Minimum 8 caractères")
        step_code_layout.addWidget(self.input_new_password)
        
        lbl_confirm = QLabel("📌 Confirmer le mot de passe")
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
        btn_layout.setSpacing(5)
        
        btn_retry = QPushButton("← Retour")
        btn_retry.setObjectName("cancelBtn")
        btn_retry.clicked.connect(self.go_back)
        
        btn_reset = QPushButton("✅ Réinitialiser")
        btn_reset.setObjectName("sendBtn")
        btn_reset.clicked.connect(self.reset_password)
        
        btn_layout.addWidget(btn_retry)
        btn_layout.addWidget(btn_reset)
        step_code_layout.addLayout(btn_layout)
        
        layout.addWidget(self.step_code_widget)
        
        # Bouton annuler
        btn_cancel = QPushButton("Annuler")
        btn_cancel.setObjectName("cancelBtn")
        btn_cancel.clicked.connect(self.reject)
        layout.addWidget(btn_cancel)
        
        self.input_email.returnPressed.connect(btn_send.click)
        self.input_code.returnPressed.connect(btn_reset.click)
    
    def send_reset_code(self):
        """Envoie le code de récupération par email"""
        email = self.input_email.text().strip()
        
        self.lbl_error.setVisible(False)
        self.input_email.setProperty("error", False)
        self.style().polish(self.input_email)
        
        if not email:
            self.lbl_error.setText("❌ Veuillez entrer votre adresse email")
            self.lbl_error.setVisible(True)
            return
        
        # Vérifier si l'email existe dans la base
        user = db.execute_one("SELECT id, email FROM utilisateurs WHERE email = %s", (email,))
        
        if not user:
            self.lbl_error.setText("❌ Aucun compte associé à cette adresse email")
            self.lbl_error.setVisible(True)
            self.input_email.setProperty("error", True)
            self.style().polish(self.input_email)
            return
        
        # Générer un code à 6 chiffres
        self.reset_code = ''.join(random.choices(string.digits, k=6))
        self.reset_email = email
        
        print(f"🔑 Code généré pour {email}: {self.reset_code}")
        
        # Envoyer l'email
        try:
            success = self.send_reset_email(email, self.reset_code)
            
            if success:
                # Passer à l'étape 2
                self.step_email_widget.setVisible(False)
                self.step_code_widget.setVisible(True)
                
                QMessageBox.information(
                    self,
                    "✅ Code envoyé",
                    f"Un code de récupération a été envoyé à {email}.",
                    QMessageBox.StandardButton.Ok
                )
                
                self.input_code.setFocus()
            else:
                # Afficher le code dans un message pour le test
                QMessageBox.information(
                    self,
                    "📌 Code de récupération",
                    f"Code: {self.reset_code}\n\n"
                    "L'email n'a pas pu être envoyé.\n"
                    "Utilisez ce code pour continuer.",
                    QMessageBox.StandardButton.Ok
                )
                self.step_email_widget.setVisible(False)
                self.step_code_widget.setVisible(True)
            
        except Exception as e:
            self.lbl_error.setText(f"❌ Erreur d'envoi: {str(e)}")
            self.lbl_error.setVisible(True)
            
            # Passer quand même à l'étape 2
            self.step_email_widget.setVisible(False)
            self.step_code_widget.setVisible(True)
    
    def send_reset_email(self, email, code):
        """Envoie l'email avec le code - Utilise les variables d'environnement"""
        try:
            # Récupérer les paramètres SMTP depuis .env
            smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
            smtp_port = int(os.getenv('SMTP_PORT', 587))
            sender_email = os.getenv('SMTP_USER', '')
            sender_password = os.getenv('SMTP_PASSWORD', '')
            
            print(f"📧 Tentative d'envoi à {email}")
            print(f"   SMTP: {smtp_host}:{smtp_port}")
            print(f"   Expéditeur: {sender_email}")
            
            if not sender_email or not sender_password:
                raise Exception("Les paramètres SMTP ne sont pas configurés dans le fichier .env")
            
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = email
            msg['Subject'] = "🔑 Récupération de mot de passe - SIGB-CI"
            
            body = f"""
Bonjour,

Vous avez demandé la réinitialisation de votre mot de passe pour l'application SIGB-CI.

📌 Votre code de récupération : {code}

Ce code est valable 10 minutes.

Si vous n'êtes pas à l'origine de cette demande, ignorez cet email.

---
SIGB-CI - Système de Gestion des Clients
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(msg)
            
            print(f"✅ Email envoyé à {email}")
            return True
                
        except Exception as e:
            print(f"❌ Erreur envoi email: {e}")
            print(f"Code de récupération: {code}")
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
            self.lbl_code_error.setText("❌ Code incorrect")
            self.lbl_code_error.setVisible(True)
            self.input_code.setProperty("error", True)
            self.style().polish(self.input_code)
            self.attempts += 1
            
            if self.attempts >= 3:
                QMessageBox.warning(
                    self,
                    "⚠️ Trop de tentatives",
                    "Vous avez effectué trop de tentatives.\n\n"
                    "Veuillez recommencer la procédure.",
                    QMessageBox.StandardButton.Ok
                )
                self.go_back()
            return
        
        if len(new_password) < 8:
            self.lbl_code_error.setText("❌ Le mot de passe doit contenir au moins 8 caractères")
            self.lbl_code_error.setVisible(True)
            self.input_new_password.setProperty("error", True)
            self.style().polish(self.input_new_password)
            return
        
        if new_password != confirm:
            self.lbl_code_error.setText("❌ Les mots de passe ne correspondent pas")
            self.lbl_code_error.setVisible(True)
            self.input_new_password.setProperty("error", True)
            self.input_confirm.setProperty("error", True)
            self.style().polish(self.input_new_password)
            self.style().polish(self.input_confirm)
            return
        
        try:
            # Mettre à jour le mot de passe
            hashed = hash_password(new_password)
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s WHERE email = %s",
                (hashed, self.reset_email)
            )
            
            QMessageBox.information(
                self,
                "✅ Succès",
                "Votre mot de passe a été réinitialisé avec succès !\n\n"
                "Vous pouvez maintenant vous connecter avec votre nouveau mot de passe.",
                QMessageBox.StandardButton.Ok
            )
            
            self.accept()
            
        except Exception as e:
            self.lbl_code_error.setText(f"❌ Erreur: {str(e)}")
            self.lbl_code_error.setVisible(True)
    
    def go_back(self):
        """Retourne à l'étape 1"""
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
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())