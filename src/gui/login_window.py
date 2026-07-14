"""
Fenêtre de connexion - Design ultra moderne avec animations
SIGB-CI Gestion des Clients
"""
import sys
import os

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame,
    QDialog, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve, QTimer, QParallelAnimationGroup
from PySide6.QtGui import QFont, QPixmap, QPainter, QColor, QLinearGradient, QBrush, QPalette

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.security.auth import auth
from src.database.connexion import db


class LoginWindow(QMainWindow):
    """Fenêtre de connexion ultra moderne avec animations"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1000, 650)
        
        # Fenêtre sans bordure
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.user_id = None
        self.requires_2fa = False
        self.password_visible = False
        self.dragging = False
        self.drag_pos = None
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
        self.setup_animations()
        
        # Animation d'entrée
        QTimer.singleShot(100, self.animate_entry)
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        self.resize(1000, 650)
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_animations(self):
        """Configure les animations d'entrée"""
        self.container = self.findChild(QFrame, "mainContainer")
        if self.container:
            self.opacity_anim = QPropertyAnimation(self.container, b"windowOpacity")
            self.opacity_anim.setDuration(600)
            self.opacity_anim.setStartValue(0.0)
            self.opacity_anim.setEndValue(1.0)
            self.opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def animate_entry(self):
        """Lance l'animation d'entrée"""
        if hasattr(self, 'container') and self.container:
            self.container.setWindowOpacity(0.0)
            self.opacity_anim.start()
    
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background: transparent;
            }
            
            QFrame#mainContainer {
                background: white;
                border-radius: 28px;
                border: 1px solid rgba(255,255,255,0.1);
            }
            
            QFrame#leftPanel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0F172A, stop:1 #1E293B);
                border-top-left-radius: 28px;
                border-bottom-left-radius: 28px;
                border-right: 1px solid rgba(255,255,255,0.05);
            }
            QFrame#rightPanel {
                background: white;
                border-top-right-radius: 28px;
                border-bottom-right-radius: 28px;
            }
            QLabel#welcomeTitle {
                font-size: 32px;
                font-weight: 700;
                color: white;
                background: transparent;
                letter-spacing: -0.5px;
            }
            QLabel#welcomeSubtitle {
                font-size: 16px;
                color: #94A3B8;
                background: transparent;
                font-weight: 300;
                letter-spacing: 1px;
            }
            QLabel#featureItem {
                color: #CBD5E1;
                font-size: 14px;
                padding: 8px 12px;
                background: transparent;
                border-radius: 8px;
            }
            QLabel#featureItem:hover {
                background: rgba(255,255,255,0.05);
            }
            QLabel#formTitle {
                font-size: 26px;
                font-weight: 700;
                color: #0F172A;
                background: transparent;
                letter-spacing: -0.3px;
            }
            QLabel#formSubtitle {
                font-size: 14px;
                color: #64748B;
                background: transparent;
            }
            QLabel#fieldLabel {
                font-weight: 600;
                color: #334155;
                font-size: 13px;
                background: transparent;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            
            /* === CHAMPS DE TEXTE === */
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 12px;
                padding: 14px 18px 14px 46px;
                font-size: 14px;
                min-height: 50px;
                background: #F8FAFC;
                color: #0F172A;
            }
            QLineEdit:hover {
                border-color: #94A3B8;
                background: #F1F5F9;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
                background: white;
                box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.1);
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
                box-shadow: 0 0 0 4px rgba(239, 68, 68, 0.1);
            }
            
            /* === BOUTON CONNEXION === */
            QPushButton#loginBtn {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4F46E5, stop:1 #7C3AED);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px;
                font-size: 15px;
                font-weight: 700;
                min-height: 52px;
                letter-spacing: 0.5px;
            }
            QPushButton#loginBtn:hover {
                box-shadow: 0 8px 30px rgba(79, 70, 229, 0.35);
            }
            
            /* === BOUTON AFFICHER MOT DE PASSE === */
            QPushButton#togglePassword {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 18px;
                padding: 0 12px;
                min-width: 44px;
                min-height: 44px;
            }
            QPushButton#togglePassword:hover {
                color: #4F46E5;
            }
            
            QLabel#errorLabel {
                color: #EF4444;
                font-size: 13px;
                background: #FEF2F2;
                padding: 12px 16px;
                border-radius: 10px;
                border-left: 4px solid #EF4444;
            }
            QLabel#errorLabel[warning="true"] {
                color: #D97706;
                background: #FFFBEB;
                border-left-color: #D97706;
            }
            
            QFrame#separator {
                background: rgba(255,255,255,0.06);
                border: none;
            }
            
            QFrame#divider {
                background: #E2E8F0;
                border: none;
            }
            
            /* === BOUTON FERMETURE === */
            QPushButton#closeBtn {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 20px;
                padding: 8px 12px;
                border-radius: 8px;
            }
            QPushButton#closeBtn:hover {
                background: #FEF2F2;
                color: #EF4444;
            }
        """)
    
    def setup_ui(self):
        # Container principal
        container = QFrame()
        container.setObjectName("mainContainer")
        
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.addWidget(container)
        
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        
        # === PANEL GAUCHE ===
        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")
        left_panel.setMinimumWidth(380)
        left_panel.setMaximumWidth(450)
        
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(50, 60, 50, 60)
        left_layout.setSpacing(16)
        
        # Logo
        logo = QLabel("🏢")
        logo.setStyleSheet("font-size: 56px; background: transparent;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(logo)
        
        # Titre
        title = QLabel("SIGB-CI")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title)
        
        subtitle = QLabel("Gestion des Clients")
        subtitle.setObjectName("welcomeSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(subtitle)
        
        # Séparateur
        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFixedHeight(1)
        left_layout.addWidget(sep)
        left_layout.addSpacing(10)
        
        # Fonctionnalités
        features = [
            ("👥", "Enregistrement rapide des clients"),
            ("🔐", "Authentification sécurisée 2FA"),
            ("📊", "Suivi des demandes en temps réel"),
            ("☁️", "Sauvegarde automatique cloud")
        ]
        
        for icon, text in features:
            lbl = QLabel(f"{icon}  {text}")
            lbl.setObjectName("featureItem")
            left_layout.addWidget(lbl)
        
        left_layout.addStretch()
        
        # Version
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
        
        # En-tête avec bouton fermeture
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Titre
        form_title = QLabel("🔐 Connexion")
        form_title.setObjectName("formTitle")
        header_layout.addWidget(form_title)
        header_layout.addStretch()
        
        # Bouton fermeture
        close_btn = QPushButton("✕")
        close_btn.setObjectName("closeBtn")
        close_btn.setFixedSize(36, 36)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        right_layout.addLayout(header_layout)
        
        form_subtitle = QLabel("Entrez vos identifiants pour accéder à l'application")
        form_subtitle.setObjectName("formSubtitle")
        right_layout.addWidget(form_subtitle)
        
        # Séparateur
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        right_layout.addWidget(divider)
        right_layout.addSpacing(15)
        
        # Email
        lbl_email = QLabel("📧 Email")
        lbl_email.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_email)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("utilisateur@agence.ci")
        self.input_email.setMinimumHeight(50)
        right_layout.addWidget(self.input_email)
        
        # Mot de passe
        lbl_password = QLabel("🔒 Mot de passe")
        lbl_password.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_password)
        
        # Layout pour mot de passe avec bouton œil
        password_layout = QHBoxLayout()
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(0)
        
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.setPlaceholderText("••••••••")
        self.input_password.setMinimumHeight(50)
        
        self.btn_toggle_password = QPushButton("👁")
        self.btn_toggle_password.setObjectName("togglePassword")
        self.btn_toggle_password.setFixedWidth(50)
        self.btn_toggle_password.clicked.connect(self.toggle_password_visibility)
        
        password_layout.addWidget(self.input_password)
        password_layout.addWidget(self.btn_toggle_password)
        right_layout.addLayout(password_layout)
        
        # 2FA
        self.lbl_2fa = QLabel("📱 Code 2FA")
        self.lbl_2fa.setObjectName("fieldLabel")
        self.lbl_2fa.setVisible(False)
        right_layout.addWidget(self.lbl_2fa)
        
        self.input_2fa = QLineEdit()
        self.input_2fa.setPlaceholderText("123456")
        self.input_2fa.setMaxLength(6)
        self.input_2fa.setVisible(False)
        self.input_2fa.setMinimumHeight(44)
        right_layout.addWidget(self.input_2fa)
        
        # Erreur
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("errorLabel")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        right_layout.addWidget(self.lbl_error)
        
        right_layout.addSpacing(10)
        
        # Bouton connexion
        self.btn_login = QPushButton("🔑  Se connecter")
        self.btn_login.setObjectName("loginBtn")
        self.btn_login.clicked.connect(self.handle_login)
        right_layout.addWidget(self.btn_login)
        
        # Lien
        forgot = QLabel("💡 Mot de passe oublié ? Contactez le Directeur")
        forgot.setStyleSheet("color: #94A3B8; font-size: 12px; background: transparent;")
        forgot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(forgot)
        
        right_layout.addStretch()
        
        # Assemblage
        container_layout.addWidget(left_panel)
        container_layout.addWidget(right_panel)
        
        # Connexion Enter
        self.input_email.returnPressed.connect(self.handle_login)
        self.input_password.returnPressed.connect(self.handle_login)
        self.input_2fa.returnPressed.connect(self.handle_login)
        
        self.input_email.setFocus()
    
    def toggle_password_visibility(self):
        """Affiche ou masque le mot de passe"""
        self.password_visible = not self.password_visible
        if self.password_visible:
            self.input_password.setEchoMode(QLineEdit.EchoMode.Normal)
            self.btn_toggle_password.setText("🙈")
        else:
            self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
            self.btn_toggle_password.setText("👁")
    
    def handle_login(self):
        email = self.input_email.text().strip()
        password = self.input_password.text().strip()
        totp_code = self.input_2fa.text().strip()
        
        self.lbl_error.setVisible(False)
        self.input_email.setProperty("error", False)
        self.input_password.setProperty("error", False)
        self.input_2fa.setProperty("error", False)
        self.style().unpolish(self.input_email)
        self.style().unpolish(self.input_password)
        self.style().unpolish(self.input_2fa)
        self.style().polish(self.input_email)
        self.style().polish(self.input_password)
        self.style().polish(self.input_2fa)
        
        if not email or not password:
            self.show_error("Veuillez remplir tous les champs")
            return
        
        if self.requires_2fa and not totp_code:
            self.show_error("Veuillez entrer le code 2FA")
            self.input_2fa.setProperty("error", True)
            self.style().unpolish(self.input_2fa)
            self.style().polish(self.input_2fa)
            return
        
        result = auth.login(email, password, totp_code if totp_code else None) # type: ignore
        
        if result['success']:
            self.user_id = result['user']['id']
            if result.get('requires_password_change', False):
                self.open_change_password_dialog()
            else:
                self.accept_login()
        elif result.get('requires_2fa', False):
            self.requires_2fa = True
            self.lbl_2fa.setVisible(True)
            self.input_2fa.setVisible(True)
            self.input_2fa.setFocus()
            self.show_error("🔐 Code 2FA requis", is_warning=True)
        else:
            self.show_error(result.get('message', 'Email ou mot de passe incorrect'))
            self.input_password.clear()
            self.input_2fa.clear()
            self.input_password.setProperty("error", True)
            self.style().unpolish(self.input_password)
            self.style().polish(self.input_password)
    
    def show_error(self, message: str, is_warning: bool = False):
        self.lbl_error.setText(message)
        self.lbl_error.setVisible(True)
        if is_warning:
            self.lbl_error.setProperty("warning", True)
        else:
            self.lbl_error.setProperty("warning", False)
        self.style().unpolish(self.lbl_error)
        self.style().polish(self.lbl_error)
    
    def accept_login(self):
        """Valide la connexion et ouvre la fenêtre principale"""
        if auth.current_user:
            self.close()
            # Ouvrir la fenêtre principale
            from gui.main_window import MainWindow
            self.main_window = MainWindow()
            self.main_window.show()
    
    def open_change_password_dialog(self):
        dialog = ChangePasswordDialog(self)
        dialog.exec()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        super().keyPressEvent(event)
    
    # === GESTION DU DÉPLACEMENT DE LA FENÊTRE ===
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()
            self.dragging = True
    
    def mouseMoveEvent(self, event):
        if self.dragging and hasattr(self, 'drag_pos'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_pos)
            self.drag_pos = event.globalPosition().toPoint()
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False


class ChangePasswordDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔐 Changement de mot de passe")
        self.setMinimumSize(480, 420)
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.FramelessDialogHint) # type: ignore
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.dragging = False
        self.drag_pos = None
        
        self.setup_ui()
        self.center_window()
    
    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        self.resize(480, 420)
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_ui(self):
        self.setStyleSheet("""
            QFrame#dialogContainer {
                background: white;
                border-radius: 24px;
                border: 1px solid rgba(255,255,255,0.1);
            }
            QLabel#title {
                font-size: 20px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#info {
                color: #64748B;
                font-size: 14px;
            }
            QLabel#label {
                font-weight: 600;
                color: #334155;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 14px 18px;
                font-size: 14px;
                min-height: 46px;
                background: #F8FAFC;
                color: #0F172A;
            }
            QLineEdit:focus {
                border-color: #4F46E5;
                background: white;
            }
            QPushButton#cancelBtn {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 10px;
                padding: 14px;
                font-weight: 600;
                min-height: 44px;
            }
            QPushButton#cancelBtn:hover {
                background: #E2E8F0;
            }
            QPushButton#saveBtn {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4F46E5, stop:1 #7C3AED);
                color: white;
                border: none;
                border-radius: 10px;
                padding: 14px;
                font-weight: 700;
                min-height: 44px;
            }
            QPushButton#saveBtn:hover {
                box-shadow: 0 8px 25px rgba(79, 70, 229, 0.35);
            }
            QLabel#error {
                color: #EF4444;
                font-size: 13px;
                background: #FEF2F2;
                padding: 12px;
                border-radius: 8px;
                border-left: 4px solid #EF4444;
            }
            QPushButton#closeBtn {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 18px;
                padding: 4px 8px;
                border-radius: 6px;
            }
            QPushButton#closeBtn:hover {
                background: #FEF2F2;
                color: #EF4444;
            }
        """)
        
        # Container
        container = QFrame()
        container.setObjectName("dialogContainer")
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(18)
        
        # En-tête avec bouton fermeture
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("🔐 Changer votre mot de passe")
        title.setObjectName("title")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setObjectName("closeBtn")
        close_btn.setFixedSize(30, 30)
        close_btn.clicked.connect(self.reject)
        header_layout.addWidget(close_btn)
        
        layout.addLayout(header_layout)
        
        info = QLabel("Pour des raisons de sécurité, définissez un nouveau mot de passe.")
        info.setObjectName("info")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setWordWrap(True)
        layout.addWidget(info)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: #E2E8F0;")
        layout.addWidget(sep)
        
        lbl_new = QLabel("📌 Nouveau mot de passe")
        lbl_new.setObjectName("label")
        layout.addWidget(lbl_new)
        
        self.input_new = QLineEdit()
        self.input_new.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_new.setPlaceholderText("•••••••• (minimum 8 caractères)")
        layout.addWidget(self.input_new)
        
        lbl_confirm = QLabel("📌 Confirmer le mot de passe")
        lbl_confirm.setObjectName("label")
        layout.addWidget(lbl_confirm)
        
        self.input_confirm = QLineEdit()
        self.input_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_confirm.setPlaceholderText("••••••••")
        layout.addWidget(self.input_confirm)
        
        self.lbl_error = QLabel("")
        self.lbl_error.setObjectName("error")
        self.lbl_error.setVisible(False)
        self.lbl_error.setWordWrap(True)
        layout.addWidget(self.lbl_error)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.setObjectName("cancelBtn")
        btn_cancel.clicked.connect(self.reject)
        
        btn_save = QPushButton("✅ Valider")
        btn_save.setObjectName("saveBtn")
        btn_save.clicked.connect(self.save_password)
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)
        
        info_bottom = QLabel("💡 Le mot de passe doit contenir au moins 8 caractères")
        info_bottom.setStyleSheet("color: #94A3B8; font-size: 12px;")
        info_bottom.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_bottom)
        
        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(container)
        
        self.input_new.returnPressed.connect(btn_save.click)
        self.input_confirm.returnPressed.connect(btn_save.click)
    
    def save_password(self):
        from src.security.hashing import hash_password
        
        new_password = self.input_new.text().strip()
        confirm_password = self.input_confirm.text().strip()
        
        self.lbl_error.setVisible(False)
        
        if len(new_password) < 8:
            self.lbl_error.setText("❌ Le mot de passe doit contenir au moins 8 caractères")
            self.lbl_error.setVisible(True)
            return
        
        if new_password != confirm_password:
            self.lbl_error.setText("❌ Les mots de passe ne correspondent pas")
            self.lbl_error.setVisible(True)
            return
        
        try:
            hashed = hash_password(new_password)
            user_id = auth.current_user.id # type: ignore
            
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s, doit_changer_mdp = FALSE, date_derniere_modification_mdp = NOW() WHERE id = %s",
                (hashed, user_id)
            )
            
            auth.current_user.doit_changer_mdp = False # type: ignore
            
            QMessageBox.information(
                self,
                "✅ Succès",
                "Votre mot de passe a été changé avec succès !",
                QMessageBox.StandardButton.Ok
            )
            
            self.accept()
            if self.parent():
                self.parent().accept_login() # type: ignore
            
        except Exception as e:
            self.lbl_error.setText(f"❌ Erreur: {str(e)}")
            self.lbl_error.setVisible(True)
    
    # === GESTION DU DÉPLACEMENT ===
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()
            self.dragging = True
    
    def mouseMoveEvent(self, event):
        if self.dragging and hasattr(self, 'drag_pos'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_pos)
            self.drag_pos = event.globalPosition().toPoint()
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.reject()
        super().keyPressEvent(event)


def run_login():
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_login()