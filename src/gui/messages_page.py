"""
Page de messagerie - SIGB-CI
Envoi d'emails et messages WhatsApp
"""
import sys
import os
import webbrowser
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QScrollArea, QTextEdit,
    QLineEdit, QGroupBox, QCheckBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.gui.style import get_app_theme


class MessagesPage(QWidget):
    """Page de messagerie"""

    COLORS = get_app_theme()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_client_id = None
        self.setup_ui()
        self.apply_styles()
        
        QTimer.singleShot(100, self.load_clients)
        QTimer.singleShot(200, self.load_messages)
    
    def apply_styles(self):
        self.setStyleSheet(f"""
            QWidget#messagesContainer {{ background: transparent; }}
            QFrame#header {{ background: {self.COLORS['white']}; border-bottom: 1px solid {self.COLORS['border']}; padding: 16px 32px; }}
            QLabel#pageTitle {{ font-size: 24px; font-weight: 700; color: {self.COLORS['text']}; letter-spacing: -0.3px; background: transparent; }}
            QLabel#pageSubtitle {{ font-size: 14px; color: {self.COLORS['text_secondary']}; background: transparent; }}
            QGroupBox {{ font-weight: 600; color: {self.COLORS['text']}; border: 1px solid {self.COLORS['border']}; border-radius: 12px; padding-top: 14px; margin-top: 6px; background: {self.COLORS['white']}; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 14px; padding: 0 8px; background: {self.COLORS['white']}; }}
            QLineEdit, QTextEdit, QComboBox {{ border: 2px solid {self.COLORS['border']}; border-radius: 12px; padding: 8px 14px; font-size: 13px; min-height: 40px; background: {self.COLORS['white']}; color: {self.COLORS['text']}; }}
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{ border-color: {self.COLORS['primary']}; }}
            QPushButton#sendEmailBtn {{ background: {self.COLORS['primary']}; color: white; border: none; border-radius: 12px; padding: 10px 22px; font-size: 14px; font-weight: 600; min-height: 40px; }}
            QPushButton#sendEmailBtn:hover {{ background: {self.COLORS['primary_light']}; }}
            QPushButton#sendWhatsAppBtn {{ background: {self.COLORS['success']}; color: white; border: none; border-radius: 12px; padding: 10px 22px; font-size: 14px; font-weight: 600; min-height: 40px; }}
            QPushButton#sendWhatsAppBtn:hover {{ background: {self.COLORS['success_hover']}; }}
            QPushButton#refreshBtn {{ background: {self.COLORS['surface_muted']}; color: {self.COLORS['text_secondary']}; border: 1px solid {self.COLORS['border']}; border-radius: 12px; padding: 10px 20px; font-weight: 500; font-size: 13px; min-height: 40px; }}
            QPushButton#refreshBtn:hover {{ background: {self.COLORS['surface_hover']}; color: {self.COLORS['text']}; }}
            QTableWidget {{ background: {self.COLORS['white']}; border: 1px solid {self.COLORS['border']}; border-radius: 12px; gridline-color: {self.COLORS['surface_muted']}; }}
            QTableWidget::item {{ padding: 12px 16px; border: none; color: {self.COLORS['text']}; background: transparent; }}
            QTableWidget::item:selected {{ background: #EEF2FF; color: {self.COLORS['text']}; }}
            QHeaderView::section {{ background: {self.COLORS['surface_alt']}; padding: 12px 16px; border: none; border-bottom: 2px solid {self.COLORS['border']}; font-weight: 600; color: {self.COLORS['text_secondary']}; font-size: 11px; text-transform: uppercase; letter-spacing: 0.3px; }}
            QLabel#clientInfo {{ color: {self.COLORS['text_secondary']}; font-size: 13px; padding: 8px; background: {self.COLORS['surface_muted']}; border-radius: 8px; }}
            QScrollArea {{ border: none; background: transparent; }}
        """)
    
    def setup_ui(self):
        """Configure l'interface"""
        self.setObjectName("messagesContainer")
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
        
        title = QLabel("💬 Messagerie")
        title.setObjectName("pageTitle")
        header_left.addWidget(title)
        
        subtitle = QLabel("Envoyez des messages aux clients")
        subtitle.setObjectName("pageSubtitle")
        header_left.addWidget(subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.setObjectName("refreshBtn")
        btn_refresh.clicked.connect(self.load_messages)
        header_layout.addWidget(btn_refresh)
        
        main_layout.addWidget(header)
        
        # Zone de contenu
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(32, 20, 32, 32)
        content_layout.setSpacing(16)
        
        # === SECTION: ENVOI DE MESSAGE ===
        send_group = QGroupBox("📤 Envoyer un message")
        send_layout = QVBoxLayout(send_group)
        send_layout.setSpacing(12)
        send_layout.setContentsMargins(16, 16, 16, 16)
        
        # Sélection du client
        client_layout = QHBoxLayout()
        client_layout.setSpacing(10)
        
        lbl_client = QLabel("Client:")
        lbl_client.setStyleSheet("font-weight: 600; color: #334155;")
        client_layout.addWidget(lbl_client)
        
        self.combo_client = QComboBox()
        self.combo_client.addItem("Sélectionnez un client...", -1)
        self.combo_client.currentIndexChanged.connect(self.on_client_selected)
        self.combo_client.setMinimumWidth(250)
        client_layout.addWidget(self.combo_client)
        
        client_layout.addStretch()
        
        self.lbl_client_info = QLabel("")
        self.lbl_client_info.setObjectName("clientInfo")
        client_layout.addWidget(self.lbl_client_info)
        
        send_layout.addLayout(client_layout)
        
        # Type de message et contenu
        grid = QGridLayout()
        grid.setVerticalSpacing(10)
        grid.setHorizontalSpacing(16)
        
        # Type de message
        grid.addWidget(QLabel("Type:"), 0, 0)
        self.combo_type = QComboBox()
        self.combo_type.addItems(["Email", "WhatsApp"])
        self.combo_type.currentTextChanged.connect(self.on_type_changed)
        grid.addWidget(self.combo_type, 0, 1)
        
        # Objet (Email uniquement)
        grid.addWidget(QLabel("Objet:"), 1, 0)
        self.input_subject = QLineEdit()
        self.input_subject.setPlaceholderText("Objet du message...")
        grid.addWidget(self.input_subject, 1, 1)
        
        # Message
        grid.addWidget(QLabel("Message:"), 2, 0)
        self.input_message = QTextEdit()
        self.input_message.setPlaceholderText("Écrivez votre message ici...")
        self.input_message.setMinimumHeight(100)
        self.input_message.setMaximumHeight(150)
        grid.addWidget(self.input_message, 2, 1)
        
        send_layout.addLayout(grid)
        
        # Boutons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addStretch()
        
        self.btn_send_email = QPushButton("📧 Envoyer par Email")
        self.btn_send_email.setObjectName("sendEmailBtn")
        self.btn_send_email.clicked.connect(self.send_email)
        btn_layout.addWidget(self.btn_send_email)
        
        self.btn_send_whatsapp = QPushButton("💬 Envoyer par WhatsApp")
        self.btn_send_whatsapp.setObjectName("sendWhatsAppBtn")
        self.btn_send_whatsapp.clicked.connect(self.send_whatsapp)
        btn_layout.addWidget(self.btn_send_whatsapp)
        
        send_layout.addLayout(btn_layout)
        
        content_layout.addWidget(send_group)
        
        # === HISTORIQUE DES MESSAGES ===
        history_group = QGroupBox("📜 Historique des messages")
        history_layout = QVBoxLayout(history_group)
        history_layout.setSpacing(8)
        history_layout.setContentsMargins(16, 16, 16, 16)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["Date", "Client", "Type", "Message", "Statut"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setShowGrid(False)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setMinimumHeight(200)
        history_layout.addWidget(self.history_table)
        
        content_layout.addWidget(history_group)
        
        main_layout.addWidget(content)
    
    def load_clients(self):
        """Charge la liste des clients"""
        try:
            clients = db.execute_query("""
                SELECT id, nom, prenom, email, telephone
                FROM visiteurs
                WHERE email IS NOT NULL OR telephone IS NOT NULL
                ORDER BY nom, prenom
            """)
            
            self.combo_client.clear()
            self.combo_client.addItem("Sélectionnez un client...", -1)
            
            if clients:
                for client in clients:
                    display = f"{client['prenom']} {client['nom']}"
                    if client['email']:
                        display += f" ({client['email']})"
                    elif client['telephone']:
                        display += f" ({client['telephone']})"
                    self.combo_client.addItem(display, client['id'])
                    
        except Exception as e:
            print(f"Erreur chargement clients: {e}")
    
    def on_client_selected(self, index):
        """Gère la sélection d'un client"""
        client_id = self.combo_client.currentData()
        self.selected_client_id = client_id if client_id != -1 else None
        
        if self.selected_client_id:
            try:
                client = db.execute_one("""
                    SELECT nom, prenom, email, telephone
                    FROM visiteurs
                    WHERE id = %s
                """, (self.selected_client_id,))
                
                if client:
                    info = f"👤 {client['prenom']} {client['nom']}"
                    if client['email']:
                        info += f" | 📧 {client['email']}"
                    if client['telephone']:
                        info += f" | 📱 {client['telephone']}"
                    self.lbl_client_info.setText(info)
                else:
                    self.lbl_client_info.setText("")
            except:
                self.lbl_client_info.setText("")
        else:
            self.lbl_client_info.setText("")
    
    def on_type_changed(self, type_text):
        """Gère le changement de type de message"""
        is_email = type_text == "Email"
        self.input_subject.setEnabled(is_email)
        self.input_subject.setVisible(is_email)
    
    def send_email(self):
        """Envoie un email (simulation)"""
        if not self.selected_client_id:
            QMessageBox.warning(self, "⚠️ Attention", "Veuillez sélectionner un client.", QMessageBox.StandardButton.Ok)
            return
        
        message = self.input_message.toPlainText().strip()
        subject = self.input_subject.text().strip()
        
        if not message:
            QMessageBox.warning(self, "⚠️ Attention", "Veuillez écrire un message.", QMessageBox.StandardButton.Ok)
            return
        
        if not subject:
            QMessageBox.warning(self, "⚠️ Attention", "Veuillez saisir un objet.", QMessageBox.StandardButton.Ok)
            return
        
        client = db.execute_one("SELECT email FROM visiteurs WHERE id = %s", (self.selected_client_id,))
        
        if not client or not client['email']:
            QMessageBox.warning(self, "⚠️ Attention", "Ce client n'a pas d'email enregistré.", QMessageBox.StandardButton.Ok)
            return
        
        self.save_message(self.selected_client_id, 'email', f"Objet: {subject}\n\n{message}", 'envoyé')
        
        QMessageBox.information(
            self,
            "✅ Message envoyé",
            f"Email envoyé à {client['email']}\n\n"
            f"Objet: {subject}\n\n"
            "⚠️ Simulation: L'envoi réel nécessite une configuration SMTP.",
            QMessageBox.StandardButton.Ok
        )
        
        self.input_message.clear()
        self.input_subject.clear()
        self.load_messages()
    
    def send_whatsapp(self):
        """Ouvre WhatsApp Web avec le message pré-rempli"""
        if not self.selected_client_id:
            QMessageBox.warning(self, "⚠️ Attention", "Veuillez sélectionner un client.", QMessageBox.StandardButton.Ok)
            return
        
        message = self.input_message.toPlainText().strip()
        
        if not message:
            QMessageBox.warning(self, "⚠️ Attention", "Veuillez écrire un message.", QMessageBox.StandardButton.Ok)
            return
        
        client = db.execute_one("SELECT telephone FROM visiteurs WHERE id = %s", (self.selected_client_id,))
        
        if not client or not client['telephone']:
            QMessageBox.warning(self, "⚠️ Attention", "Ce client n'a pas de téléphone enregistré.", QMessageBox.StandardButton.Ok)
            return
        
        phone = client['telephone'].replace(' ', '').replace('-', '').replace('+', '')
        if phone.startswith('0'):
            phone = '225' + phone[1:]
        
        encoded_message = message.replace(' ', '%20').replace('\n', '%0A')
        url = f"https://wa.me/{phone}?text={encoded_message}"
        
        self.save_message(self.selected_client_id, 'whatsapp', message, 'envoyé')
        webbrowser.open(url)
        
        QMessageBox.information(
            self,
            "💬 WhatsApp ouvert",
            "WhatsApp s'ouvre avec le message pré-rempli.\n\n"
            "Cliquez sur 'Envoyer' dans WhatsApp pour finaliser l'envoi.",
            QMessageBox.StandardButton.Ok
        )
        
        self.input_message.clear()
        self.load_messages()
    
    def save_message(self, client_id, msg_type, content, status):
        """Sauvegarde un message dans la base de données"""
        try:
            assert auth.current_user is not None
            db.insert_and_get_id("""
                INSERT INTO messages (visiteur_id, expediteur_id, contenu, type, lu, date_envoi)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (client_id, auth.current_user.id, content, msg_type, False, datetime.now()))
        except Exception as e:
            print(f"Erreur sauvegarde message: {e}")
    
    def load_messages(self):
        """Charge l'historique des messages"""
        try:
            messages = db.execute_query("""
                SELECT m.id, m.date_envoi, m.contenu, m.type,
                       v.nom, v.prenom, v.email, v.telephone,
                       u.nom as expediteur
                FROM messages m
                JOIN visiteurs v ON m.visiteur_id = v.id
                LEFT JOIN utilisateurs u ON m.expediteur_id = u.id
                ORDER BY m.date_envoi DESC
                LIMIT 50
            """)
            
            self.history_table.setRowCount(len(messages) if messages else 0)
            
            if messages:
                for row, msg in enumerate(messages):
                    date_str = msg['date_envoi'].strftime("%d/%m/%Y %H:%M") if msg['date_envoi'] else '-'
                    self.history_table.setItem(row, 0, QTableWidgetItem(date_str))
                    
                    self.history_table.setItem(row, 1, QTableWidgetItem(f"{msg['prenom']} {msg['nom']}"))
                    
                    type_item = QTableWidgetItem("📧 Email" if msg['type'] == 'email' else "💬 WhatsApp")
                    type_item.setForeground(QColor("#2563EB" if msg['type'] == 'email' else "#22C55E"))
                    self.history_table.setItem(row, 2, type_item)
                    
                    content = msg['contenu'][:50] + "..." if len(msg['contenu']) > 50 else msg['contenu']
                    self.history_table.setItem(row, 3, QTableWidgetItem(content))
                    
                    status_item = QTableWidgetItem("✅ Envoyé")
                    status_item.setForeground(QColor("#22C55E"))
                    self.history_table.setItem(row, 4, status_item)
                    
        except Exception as e:
            print(f"Erreur chargement messages: {e}")
