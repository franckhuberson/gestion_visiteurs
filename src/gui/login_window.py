"""
Fenêtre de connexion - SIGB-CI Gestion des Clients
Version simplifiée - Un seul utilisateur (Secrétaire)
"""
import sys
import os

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QFrame,
    QDialog
)
from PySide6.QtCore import Qt

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.security.auth import auth
from src.database.connexion import db


class LoginWindow(QMainWindow):
    """Fenêtre de connexion simplifiée"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1000, 650)
        
        self.user_id = None
        self.password_visible = False
        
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
                font-size: 32px;
                font-weight: 700;
                color: white;
                background: transparent;
            }
            QLabel#welcomeSubtitle {
                font-size: 16px;
                color: #94A3B8;
                background: transparent;
            }
            QLabel#featureItem {
                color: #CBD5E1;
                font-size: 14px;
                padding: 8px 0;
                background: transparent;
            }
            QLabel#formTitle {
                font-size: 24px;
                font-weight: 700;
                color: #0F172A;
                background: transparent;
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
                padding-top: 5px;
            }
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 44px;
                background: white;
                color: #0F172A;
            }
            QLineEdit:focus { border-color: #4F46E5; }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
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
            QLabel#errorLabel {
                color: #EF4444;
                font-size: 13px;
                background: #FEF2F2;
                padding: 10px 14px;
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
            ("📊", "Suivi et statistiques"),
            ("☁️", "Sauvegarde automatique cloud")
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
        self.input_email.setPlaceholderText("exemple@agence.ci")
        right_layout.addWidget(self.input_email)
        
        lbl_password = QLabel("🔑 Mot de passe")
        lbl_password.setObjectName("fieldLabel")
        right_layout.addWidget(lbl_password)
        
        # Layout pour mot de passe avec bouton œil
        password_layout = QHBoxLayout()
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(0)
        
        self.input_password = QLineEdit()
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_password.setPlaceholderText("••••••••")
        
        self.btn_toggle_password = QPushButton("👁")
        self.btn_toggle_password.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #94A3B8;
                font-size: 16px;
                padding: 0 12px;
                min-width: 40px;
                min-height: 40px;
            }
            QPushButton:hover { color: #4F46E5; }
        """)
        self.btn_toggle_password.clicked.connect(self.toggle_password_visibility)
        
        password_layout.addWidget(self.input_password)
        password_layout.addWidget(self.btn_toggle_password)
        right_layout.addLayout(password_layout)
        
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
        forgot = QLabel("💡 Mot de passe oublié ? Contactez le responsable")
        forgot.setStyleSheet("color: #94A3B8; font-size: 12px; background: transparent;")
        forgot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(forgot)
        
        right_layout.addStretch()
        
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        
        # Connexion Enter
        self.input_email.returnPressed.connect(self.handle_login)
        self.input_password.returnPressed.connect(self.handle_login)
        
        self.input_email.setFocus()
    
    def toggle_password_visibility(self):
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
        
        self.lbl_error.setVisible(False)
        self.input_email.setProperty("error", False)
        self.input_password.setProperty("error", False)
        
        if not email or not password:
            self.show_error("Veuillez remplir tous les champs")
            return
        
        result = auth.login(email, password)
        
        if result['success']:
            self.user_id = result['user']['id']
            if result.get('requires_password_change', False):
                self.open_change_password_dialog()
            else:
                self.accept_login()
        else:
            self.show_error(result.get('message', 'Email ou mot de passe incorrect'))
            self.input_password.clear()
            self.input_password.setProperty("error", True)
            self.style().polish(self.input_password)
    
    def show_error(self, message: str):
        self.lbl_error.setText(message)
        self.lbl_error.setVisible(True)
    
    def accept_login(self):
        if auth.current_user:
            QMessageBox.information(
                self,
                "✅ Connexion réussie",
                f"Bienvenue {auth.current_user.nom} !",
                QMessageBox.StandardButton.Ok
            )
            self.close()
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


class ChangePasswordDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔐 Changement de mot de passe")
        self.setMinimumSize(480, 420)
        self.setModal(True)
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
                font-size: 14px;
            }
            QLabel#label {
                font-weight: 600;
                color: #334155;
                font-size: 13px;
            }
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 44px;
                background: white;
                color: #0F172A;
            }
            QLineEdit:focus { border-color: #4F46E5; }
            QPushButton#cancelBtn {
                background: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-weight: 600;
                min-height: 44px;
            }
            QPushButton#cancelBtn:hover { background: #E2E8F0; }
            QPushButton#saveBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-weight: 600;
                min-height: 44px;
            }
            QPushButton#saveBtn:hover { background: #4338CA; }
            QLabel#error {
                color: #EF4444;
                font-size: 13px;
                background: #FEF2F2;
                padding: 10px;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(18)
        
        title = QLabel("🔐 Changer votre mot de passe")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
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
            user_id = auth.current_user.id
            
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s, doit_changer_mdp = FALSE, date_derniere_modification_mdp = NOW() WHERE id = %s",
                (hashed, user_id)
            )
            
            auth.current_user.doit_changer_mdp = False
            
            QMessageBox.information(
                self,
                "✅ Succès",
                "Votre mot de passe a été changé avec succès !",
                QMessageBox.StandardButton.Ok
            )
            
            self.accept()
            if self.parent():
                self.parent().accept_login()
            
        except Exception as e:
            self.lbl_error.setText(f"❌ Erreur: {str(e)}")
            self.lbl_error.setVisible(True)
    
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