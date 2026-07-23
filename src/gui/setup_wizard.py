"""
Assistant de configuration - Premier lancement
SIGB-CI
"""
import sys
import os
import random
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from PySide6.QtWidgets import (
    QWizard, QWizardPage, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QProgressBar, QCheckBox,
    QSpacerItem, QSizePolicy, QDialog, QApplication
)
from PySide6.QtCore import Qt, Signal, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPixmap, QFont, QColor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.hashing import hash_password
from src.utils.first_run import first_run


def send_confirmation_email(email, code, subject="🔐 Code de confirmation - SIGB-CI"):
    """Envoie un email de confirmation avec un code"""
    try:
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
        msg['Subject'] = subject
        
        body = f"""
Bonjour,

Vous avez demandé une confirmation pour l'application SIGB-CI.

📌 Votre code de confirmation : {code}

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
        return False


class AnimatedButton(QPushButton):
    """Bouton avec animation au clic"""
    
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(100)
        self.animation.setEasingCurve(QEasingCurve.Type.OutQuad)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Effet de zoom
            geom = self.geometry()
            self.animation.setStartValue(geom)
            self.animation.setEndValue(geom.adjusted(2, 2, -4, -4))
            self.animation.start()
        super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Retour à la normale
            geom = self.geometry()
            self.animation.setStartValue(geom)
            self.animation.setEndValue(geom.adjusted(-2, -2, 4, 4))
            self.animation.start()
        super().mouseReleaseEvent(event)


class PasswordLineEdit(QLineEdit):
    """Champ de mot de passe avec bouton pour afficher/masquer - VISIBLE"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.password_visible = False
        self.setEchoMode(QLineEdit.EchoMode.Password)
        
        # Créer un conteneur avec layout
        self.container = QFrame(self)
        self.container.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
            }
        """)
        self.container.setGeometry(0, 0, self.width(), self.height())
        
        # Layout horizontal pour le bouton
        layout = QHBoxLayout(self.container)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(0)
        layout.addStretch()
        
        # Bouton visible avec style
        self.toggle_button = QPushButton("👁")
        self.toggle_button.setFixedSize(32, 32)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 2px solid #CBD5E1;
                border-radius: 16px;
                color: #64748B;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #F1F5F9;
                border-color: #4F46E5;
                color: #4F46E5;
            }
            QPushButton:pressed {
                background: #E2E8F0;
            }
        """)
        self.toggle_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_button.clicked.connect(self.toggle_password_visibility)
        layout.addWidget(self.toggle_button)
        
        # Mettre à jour la position du conteneur
        self.container.raise_()
    
    def resizeEvent(self, event):
        """Met à jour la taille du conteneur lors du redimensionnement"""
        self.container.setGeometry(0, 0, self.width(), self.height())
        super().resizeEvent(event)
    
    def toggle_password_visibility(self):
        self.password_visible = not self.password_visible
        if self.password_visible:
            self.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_button.setText("🙈")
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: #EEF2FF;
                    border: 2px solid #4F46E5;
                    border-radius: 16px;
                    color: #4F46E5;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background: #E0E7FF;
                }
            """)
        else:
            self.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_button.setText("👁")
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: 2px solid #CBD5E1;
                    border-radius: 16px;
                    color: #64748B;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background: #F1F5F9;
                    border-color: #4F46E5;
                    color: #4F46E5;
                }
            """)
    
    def focusInEvent(self, event):
        """Met en surbrillance le bouton quand le champ est focus"""
        if not self.password_visible:
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: 2px solid #4F46E5;
                    border-radius: 16px;
                    color: #4F46E5;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background: #F1F5F9;
                }
            """)
        super().focusInEvent(event)
    
    def focusOutEvent(self, event):
        """Remet le style normal quand le champ perd le focus"""
        if not self.password_visible:
            self.toggle_button.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    border: 2px solid #CBD5E1;
                    border-radius: 16px;
                    color: #64748B;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background: #F1F5F9;
                    border-color: #4F46E5;
                    color: #4F46E5;
                }
            """)
        super().focusOutEvent(event)


class CodeVerificationPage(QWizardPage):
    """Page de vérification par code email"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Vérification par email")
        self.setSubTitle("Un code de confirmation a été envoyé à votre adresse email")
        
        self.verification_code = None
        self.email = None
        self.attempts = 0
        
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(30, 15, 30, 15)
        
        info = QLabel("📩 Veuillez entrer le code à 6 chiffres reçu par email.")
        info.setStyleSheet("color: #64748B; font-size: 13px;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        
        # Code
        lbl_code = QLabel("📝 Code de confirmation *")
        lbl_code.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
        layout.addWidget(lbl_code)
        
        self.input_code = QLineEdit()
        self.input_code.setPlaceholderText("Entrez le code à 6 chiffres")
        self.input_code.setMaxLength(6)
        self.input_code.setMinimumHeight(36)
        self.input_code.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 16px;
                min-height: 36px;
                background: #FFFFFF;
                color: #0F172A;
                text-align: center;
                letter-spacing: 6px;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
        """)
        layout.addWidget(self.input_code)
        
        self.lbl_error = QLabel("")
        self.lbl_error.setStyleSheet("color: #EF4444; font-size: 12px;")
        self.lbl_error.setVisible(False)
        layout.addWidget(self.lbl_error)
        
        # Bouton renvoyer
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_resend = AnimatedButton("📨 Renvoyer le code")
        self.btn_resend.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #4F46E5;
                border: none;
                font-size: 12px;
                font-weight: 600;
                padding: 6px 12px;
            }
            QPushButton:hover {
                color: #4338CA;
                text-decoration: underline;
            }
        """)
        self.btn_resend.clicked.connect(self.resend_code)
        btn_layout.addWidget(self.btn_resend)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        layout.addStretch()
    
    def initializePage(self):
        """Initialise la page avec les données du wizard"""
        self.verification_code = ''.join(random.choices(string.digits, k=6))
        self.email = self.wizard().admin_data['email']
        
        # Envoyer le code par email
        self.send_code()
    
    def send_code(self):
        """Envoie le code par email avec feedback"""
        # Afficher un message de chargement
        QMessageBox.information(
            self,
            "📧 Envoi en cours",
            f"Envoi du code de confirmation à {self.email}...\n\n"
            "Veuillez patienter quelques secondes.",
            QMessageBox.StandardButton.Ok
        )
        
        success = send_confirmation_email(
            self.email, 
            self.verification_code,
            "📧 Code de confirmation - SIGB-CI"
        )
        
        if success:
            QMessageBox.information(
                self,
                "✅ Code envoyé",
                f"Un code de confirmation a été envoyé à {self.email}.",
                QMessageBox.StandardButton.Ok
            )
        else:
            # Afficher le code dans la console et dans un message
            print(f"Code de confirmation: {self.verification_code}")
            QMessageBox.warning(
                self,
                "⚠️ Envoi impossible",
                f"Impossible d'envoyer l'email à {self.email}.\n\n"
                f"Code de confirmation : {self.verification_code}\n\n"
                "Veuillez entrer ce code manuellement.\n\n"
                "💡 Vérifiez les paramètres SMTP dans le fichier .env",
                QMessageBox.StandardButton.Ok
            )
    
    def resend_code(self):
        """Renvoyer le code par email"""
        self.verification_code = ''.join(random.choices(string.digits, k=6))
        
        QMessageBox.information(
            self,
            "📧 Envoi en cours",
            f"Envoi d'un nouveau code à {self.email}...",
            QMessageBox.StandardButton.Ok
        )
        
        success = send_confirmation_email(
            self.email, 
            self.verification_code,
            "📧 Nouveau code de confirmation - SIGB-CI"
        )
        
        if success:
            QMessageBox.information(
                self,
                "✅ Code renvoyé",
                f"Un nouveau code a été envoyé à {self.email}.",
                QMessageBox.StandardButton.Ok
            )
        else:
            print(f"Nouveau code de confirmation: {self.verification_code}")
            QMessageBox.warning(
                self,
                "⚠️ Erreur",
                f"Impossible d'envoyer l'email à {self.email}.\n\n"
                f"Code de confirmation : {self.verification_code}\n\n"
                "💡 Vérifiez les paramètres SMTP dans le fichier .env",
                QMessageBox.StandardButton.Ok
            )
    
    def validatePage(self):
        """Valide le code saisi"""
        code = self.input_code.text().strip()
        self.lbl_error.setVisible(False)
        self.input_code.setProperty("error", False)
        self.style().polish(self.input_code)
        
        if code != self.verification_code:
            self.lbl_error.setText("❌ Code incorrect")
            self.lbl_error.setVisible(True)
            self.input_code.setProperty("error", True)
            self.style().polish(self.input_code)
            self.attempts += 1
            
            if self.attempts >= 3:
                QMessageBox.warning(
                    self,
                    "⚠️ Trop de tentatives",
                    "Vous avez effectué trop de tentatives.\n\n"
                    "Cliquez sur 'Renvoyer le code' pour obtenir un nouveau code.",
                    QMessageBox.StandardButton.Ok
                )
                self.resend_code()
                self.attempts = 0
            
            return False
        
        return True


class WelcomePage(QWizardPage):
    """Page de bienvenue"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Bienvenue dans SIGB-CI")
        self.setSubTitle("Assistant de configuration initiale")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(30, 15, 30, 15)
        
        # Logo
        logo_label = QLabel("🏢")
        logo_label.setStyleSheet("font-size: 48px;")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo_label)
        
        # Titre
        title = QLabel("SIGB-CI")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #0F172A;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("Système de Gestion des Clients")
        subtitle.setStyleSheet("font-size: 13px; color: #64748B;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(10)
        
        info = QLabel(
            "Cet assistant va vous guider pour configurer votre compte administrateur.\n\n"
            "Vous aurez besoin de :\n"
            "• Une adresse email valide\n"
            "• Un mot de passe sécurisé (8 caractères minimum)\n\n"
            "Une vérification par email sera effectuée."
        )
        info.setStyleSheet("color: #475569; font-size: 12px; line-height: 1.5;")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        layout.addWidget(info)
        
        layout.addStretch()


class AdminConfigPage(QWizardPage):
    """Page de configuration de l'administrateur"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Configuration administrateur")
        self.setSubTitle("Créez votre compte administrateur")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(30, 15, 30, 15)
        
        # Email
        lbl_email = QLabel("📧 Adresse email *")
        lbl_email.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
        layout.addWidget(lbl_email)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("admin@votreentreprise.com")
        self.input_email.setMinimumHeight(36)
        self.input_email.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                min-height: 36px;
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
        """)
        layout.addWidget(self.input_email)
        
        layout.addSpacing(4)
        
        # Mot de passe
        lbl_password = QLabel("🔑 Mot de passe *")
        lbl_password.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
        layout.addWidget(lbl_password)
        
        self.input_password = PasswordLineEdit()
        self.input_password.setPlaceholderText("8 caractères minimum")
        self.input_password.setMinimumHeight(36)
        self.input_password.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                min-height: 36px;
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
        """)
        layout.addWidget(self.input_password)
        
        # Confirmation
        lbl_confirm = QLabel("✅ Confirmer le mot de passe *")
        lbl_confirm.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
        layout.addWidget(lbl_confirm)
        
        self.input_confirm = PasswordLineEdit()
        self.input_confirm.setPlaceholderText("Confirmez votre mot de passe")
        self.input_confirm.setMinimumHeight(36)
        self.input_confirm.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                min-height: 36px;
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
        """)
        layout.addWidget(self.input_confirm)
        
        layout.addSpacing(6)
        
        # Conseils
        tips_frame = QFrame()
        tips_frame.setStyleSheet("""
            QFrame {
                background: #F1F5F9;
                border-radius: 8px;
                padding: 10px 14px;
            }
        """)
        tips_layout = QVBoxLayout(tips_frame)
        tips_layout.setSpacing(3)
        
        tips = [
            "🔒 Utilisez au moins 8 caractères",
            "🔑 Mélangez lettres, chiffres et symboles",
            "❌ Évitez les mots courants"
        ]
        
        for tip in tips:
            lbl = QLabel(tip)
            lbl.setStyleSheet("color: #475569; font-size: 11px; padding: 1px 0;")
            tips_layout.addWidget(lbl)
        
        layout.addWidget(tips_frame)
        
        layout.addStretch()
    
    def validatePage(self):
        """Valide les champs avant de passer à la page suivante"""
        email = self.input_email.text().strip()
        password = self.input_password.text().strip()
        confirm = self.input_confirm.text().strip()
        
        # Réinitialiser les styles d'erreur
        for field in [self.input_email, self.input_password, self.input_confirm]:
            field.setProperty("error", False)
            self.style().polish(field)
        
        errors = []
        
        if not email:
            errors.append("L'adresse email est requise")
            self.input_email.setProperty("error", True)
            self.style().polish(self.input_email)
        elif '@' not in email or '.' not in email:
            errors.append("L'adresse email n'est pas valide")
            self.input_email.setProperty("error", True)
            self.style().polish(self.input_email)
        
        if not password:
            errors.append("Le mot de passe est requis")
            self.input_password.setProperty("error", True)
            self.style().polish(self.input_password)
        elif len(password) < 8:
            errors.append("Le mot de passe doit contenir au moins 8 caractères")
            self.input_password.setProperty("error", True)
            self.style().polish(self.input_password)
        
        if password != confirm:
            errors.append("Les mots de passe ne correspondent pas")
            self.input_confirm.setProperty("error", True)
            self.style().polish(self.input_confirm)
        
        if errors:
            QMessageBox.warning(
                self,
                "⚠️ Erreur de validation",
                "Veuillez corriger les erreurs suivantes:\n- " + "\n- ".join(errors),
                QMessageBox.StandardButton.Ok
            )
            return False
        
        # Stocker les données pour la page suivante
        self.wizard().admin_data = {
            'email': email,
            'password': password
        }
        
        return True


class SummaryPage(QWizardPage):
    """Page récapitulative"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Récapitulatif")
        self.setSubTitle("Vérifiez les informations avant de finaliser")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(30, 15, 30, 15)
        
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                padding: 16px;
            }
        """)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(8)
        
        self.email_label = QLabel("📧 Email : ")
        self.email_label.setStyleSheet("font-size: 14px; padding: 2px 0;")
        info_layout.addWidget(self.email_label)
        
        self.password_label = QLabel("🔒 Mot de passe : ********")
        self.password_label.setStyleSheet("font-size: 14px; padding: 2px 0;")
        info_layout.addWidget(self.password_label)
        
        layout.addWidget(info_frame)
        
        note = QLabel(
            "✅ Une vérification par email sera effectuée.\n"
            "Un code de confirmation vous sera envoyé."
        )
        note.setStyleSheet("color: #64748B; font-size: 12px;")
        note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(note)
        
        layout.addStretch()


class ProgressPage(QWizardPage):
    """Page de progression"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTitle("Configuration en cours")
        self.setSubTitle("Veuillez patienter...")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(30, 20, 30, 20)
        
        self.status_label = QLabel("🔄 Création du compte administrateur...")
        self.status_label.setStyleSheet("font-size: 15px; font-weight: 500; color: #0F172A;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setMinimumHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 6px;
                background: #F1F5F9;
                height: 8px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: #4F46E5;
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        self.detail_label = QLabel("")
        self.detail_label.setStyleSheet("color: #64748B; font-size: 12px;")
        self.detail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.detail_label)
        
        layout.addStretch()
    
    def initializePage(self):
        """Lance la configuration"""
        self.setFinalPage(True)
        QTimer.singleShot(500, self.run_setup)
    
    def run_setup(self):
        """Exécute la configuration"""
        admin_data = self.wizard().admin_data
        email = admin_data['email']
        password = admin_data['password']
        
        self.detail_label.setText("Connexion à la base de données...")
        self.progress_bar.setValue(20)
        
        try:
            # Vérifier si l'utilisateur existe déjà
            self.detail_label.setText("Vérification de la base de données...")
            self.progress_bar.setValue(40)
            
            existing = db.execute_one(
                "SELECT id FROM utilisateurs WHERE email = %s",
                (email,)
            )
            
            if existing:
                QMessageBox.warning(
                    self,
                    "⚠️ Compte existant",
                    f"Un compte avec l'email {email} existe déjà.\n"
                    "Veuillez utiliser une autre adresse email.",
                    QMessageBox.StandardButton.Ok
                )
                self.wizard().reject()
                return
            
            # Créer l'utilisateur administrateur
            self.detail_label.setText("Création du compte administrateur...")
            self.progress_bar.setValue(60)
            
            hashed_password = hash_password(password)
            
            user_id = db.insert_and_get_id("""
                INSERT INTO utilisateurs (
                    nom, email, mot_de_passe_hash, role, 
                    date_creation, actif, doit_changer_mdp
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                "Administrateur", 
                email, 
                hashed_password, 
                'admin', 
                datetime.now(), 
                True,         
                False         
            ))
            
            self.detail_label.setText("Finalisation de la configuration...")
            self.progress_bar.setValue(80)
            
            # Marquer la configuration comme terminée
            first_run.mark_setup_done()
            
            self.progress_bar.setValue(100)
            self.detail_label.setText("✅ Configuration terminée avec succès !")
            self.status_label.setText("✅ Compte administrateur créé !")
            self.status_label.setStyleSheet("font-size: 15px; font-weight: 500; color: #10B981;")
            
            QTimer.singleShot(1000, self.wizard().accept)
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de la configuration :\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )
            self.wizard().reject()


class UninstallConfirmationDialog(QDialog):
    """Dialogue de confirmation pour la désinstallation avec code email"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🗑️ Confirmation de désinstallation")
        self.setMinimumSize(400, 300)
        self.setModal(True)
        
        self.verification_code = None
        self.email = None
        self.attempts = 0
        
        # Récupérer l'email de l'utilisateur
        user = db.execute_one("SELECT email FROM utilisateurs LIMIT 1")
        if user:
            self.email = user['email']
        
        self.setup_ui()
        self.center_window()
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_ui(self):
        self.setStyleSheet("""
            QDialog {
                background: #FFFFFF;
                border-radius: 12px;
            }
            QLabel#title {
                font-size: 18px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#info {
                color: #64748B;
                font-size: 13px;
            }
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 16px;
                min-height: 36px;
                background: #FFFFFF;
                color: #0F172A;
                text-align: center;
                letter-spacing: 6px;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
            QPushButton#cancelBtn {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton#cancelBtn:hover {
                background: #E2E8F0;
            }
            QPushButton#confirmBtn {
                background: #EF4444;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton#confirmBtn:hover {
                background: #DC2626;
            }
            QPushButton#resendBtn {
                background: transparent;
                color: #4F46E5;
                border: none;
                font-size: 12px;
                font-weight: 600;
                padding: 6px 12px;
            }
            QPushButton#resendBtn:hover {
                color: #4338CA;
                text-decoration: underline;
            }
            QLabel#error {
                color: #EF4444;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(12)
        
        title = QLabel("🗑️ Désinstallation")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        info = QLabel("Un code de confirmation va être envoyé à votre email.")
        info.setObjectName("info")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        
        if self.email:
            info2 = QLabel(f"📧 {self.email}")
            info2.setStyleSheet("color: #4F46E5; font-weight: 600; font-size: 14px;")
            info2.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(info2)
        
        layout.addSpacing(5)
        
        lbl_code = QLabel("📝 Entrez le code reçu par email")
        lbl_code.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
        layout.addWidget(lbl_code)
        
        self.input_code = QLineEdit()
        self.input_code.setPlaceholderText("Code à 6 chiffres")
        self.input_code.setMaxLength(6)
        layout.addWidget(self.input_code)
        
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("error")
        self.lbl_error.setVisible(False)
        layout.addWidget(self.lbl_error)
        
        btn_resend = AnimatedButton("📨 Renvoyer le code")
        btn_resend.setObjectName("resendBtn")
        btn_resend.clicked.connect(self.resend_code)
        layout.addWidget(btn_resend)
        
        layout.addSpacing(10)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        btn_cancel = AnimatedButton("Annuler")
        btn_cancel.setObjectName("cancelBtn")
        btn_cancel.clicked.connect(self.reject)
        
        btn_confirm = AnimatedButton("🗑️ Confirmer la désinstallation")
        btn_confirm.setObjectName("confirmBtn")
        btn_confirm.clicked.connect(self.confirm_uninstall)
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_confirm)
        layout.addLayout(btn_layout)
        
        # Générer et envoyer le code
        self.resend_code()
    
    def resend_code(self):
        """Renvoyer le code par email"""
        if not self.email:
            QMessageBox.warning(
                self,
                "⚠️ Erreur",
                "Aucun email trouvé. Veuillez contacter l'administrateur.",
                QMessageBox.StandardButton.Ok
            )
            return
        
        self.verification_code = ''.join(random.choices(string.digits, k=6))
        success = send_confirmation_email(
            self.email,
            self.verification_code,
            "🗑️ Code de désinstallation - SIGB-CI"
        )
        
        if success:
            QMessageBox.information(
                self,
                "✅ Code envoyé",
                f"Un code de confirmation a été envoyé à {self.email}.",
                QMessageBox.StandardButton.Ok
            )
        else:
            # Afficher le code dans la console
            print(f"Code de désinstallation: {self.verification_code}")
            QMessageBox.warning(
                self,
                "⚠️ Envoi impossible",
                f"Impossible d'envoyer l'email à {self.email}.\n\n"
                f"Code de désinstallation : {self.verification_code}\n\n"
                "Veuillez entrer ce code manuellement.\n\n"
                "💡 Vérifiez les paramètres SMTP dans le fichier .env",
                QMessageBox.StandardButton.Ok
            )
    
    def confirm_uninstall(self):
        """Confirmer la désinstallation"""
        code = self.input_code.text().strip()
        self.lbl_error.setVisible(False)
        self.input_code.setProperty("error", False)
        self.style().polish(self.input_code)
        
        if code != self.verification_code:
            self.lbl_error.setText("❌ Code incorrect")
            self.lbl_error.setVisible(True)
            self.input_code.setProperty("error", True)
            self.style().polish(self.input_code)
            self.attempts += 1
            
            if self.attempts >= 3:
                QMessageBox.warning(
                    self,
                    "⚠️ Trop de tentatives",
                    "Vous avez effectué trop de tentatives.\n\n"
                    "Cliquez sur 'Renvoyer le code' pour obtenir un nouveau code.",
                    QMessageBox.StandardButton.Ok
                )
                self.resend_code()
                self.attempts = 0
            
            return
        
        # Confirmer la suppression
        reply = QMessageBox.question(
            self,
            "🗑️ Confirmation finale",
            "⚠️ Attention ! Cette action est irréversible.\n\n"
            "Toutes les données seront supprimées.\n\n"
            "Êtes-vous sûr de vouloir désinstaller ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.accept()


class SetupWizard(QWizard):
    """Assistant de configuration complet"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.admin_data = {}
        
        self.setWindowTitle("SIGB-CI - Configuration initiale")
        self.setMinimumSize(500, 450)
        self.resize(520, 480)
        self.setWizardStyle(QWizard.ModernStyle)
        
        # Désactiver le bouton Annuler
        self.setOption(QWizard.NoCancelButton, True)
        
        # Ajouter les pages
        self.addPage(WelcomePage())
        self.addPage(AdminConfigPage())
        self.addPage(CodeVerificationPage())
        self.addPage(SummaryPage())
        self.addPage(ProgressPage())
        
        # Style
        self.setStyleSheet("""
            QWizard {
                background: #F8FAFC;
            }
            QWizardPage {
                background: #FFFFFF;
                border-radius: 10px;
                padding: 20px;
            }
            QWizardTitle {
                font-size: 18px;
                font-weight: 700;
                color: #0F172A;
            }
            QWizardSubTitle {
                font-size: 12px;
                color: #64748B;
            }
            QPushButton {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 12px;
                min-height: 34px;
            }
            QPushButton:hover {
                background: #E2E8F0;
            }
            QPushButton[class="QPushButton"] {
                background: #4F46E5;
                color: white;
            }
            QPushButton[class="QPushButton"]:hover {
                background: #4338CA;
            }
        """)
    
    def reject(self):
        """Confirme la sortie"""
        reply = QMessageBox.question(
            self,
            "Quitter la configuration",
            "Êtes-vous sûr de vouloir quitter ?\n\n"
            "La configuration est nécessaire pour utiliser l'application.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Marquer comme non configuré
            first_run.reset()
            super().reject()