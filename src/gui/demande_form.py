"""
Formulaire d'ajout/modification de demande
SIGB-CI Gestion des Clients
"""
import sys
import os
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QFileDialog, QScrollArea,
    QCheckBox, QTextEdit, QGroupBox, QTabWidget,
    QListWidget, QListWidgetItem, QDateEdit
)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QPixmap

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.utils.notifications import send_demande_notification


class DemandeForm(QWidget):
    """Formulaire de demande en pleine page"""
    
    back_to_list = Signal()
    demande_saved = Signal()
    
    def __init__(self, parent=None, demande_data=None, client_id=None):
        super().__init__(parent)
        
        self.demande_data = demande_data
        self.is_edit_mode = demande_data is not None
        self.client_id = client_id
        
        self.setup_ui()
        self.apply_styles()
        self.load_clients()
        
        if self.is_edit_mode:
            self.load_demande_data()
    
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
            
            QLineEdit, QTextEdit, QComboBox, QDateEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 38px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus {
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
        
        title = QLabel("📋 Nouvelle demande" if not self.is_edit_mode else "✏️ Modifier la demande")
        title.setObjectName("title")
        header_left.addWidget(title)
        
        subtitle = QLabel("Remplissez les informations de la demande")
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
        
        # Client
        lbl_client = QLabel("Client *")
        lbl_client.setObjectName("fieldLabel")
        grid.addWidget(lbl_client, 0, 0)
        
        self.combo_client = QComboBox()
        self.combo_client.addItem("Sélectionnez un client...", -1)
        grid.addWidget(self.combo_client, 0, 1)
        
        # Type de demande
        lbl_type = QLabel("Type de demande *")
        lbl_type.setObjectName("fieldLabel")
        grid.addWidget(lbl_type, 1, 0)
        
        self.combo_type = QComboBox()
        self.combo_type.addItems(["Achat", "Location", "Estimation", "Autre"])
        grid.addWidget(self.combo_type, 1, 1)
        
        # Description
        lbl_description = QLabel("Description")
        lbl_description.setObjectName("fieldLabel")
        grid.addWidget(lbl_description, 2, 0)
        
        self.input_description = QTextEdit()
        self.input_description.setPlaceholderText("Détails de la demande...")
        self.input_description.setMaximumHeight(100)
        grid.addWidget(self.input_description, 2, 1)
        
        # Commentaires
        lbl_commentaires = QLabel("Commentaires internes")
        lbl_commentaires.setObjectName("fieldLabel")
        grid.addWidget(lbl_commentaires, 3, 0)
        
        self.input_commentaires = QTextEdit()
        self.input_commentaires.setPlaceholderText("Commentaires pour le suivi interne...")
        self.input_commentaires.setMaximumHeight(80)
        grid.addWidget(self.input_commentaires, 3, 1)
        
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
        self.btn_save.clicked.connect(self.save_demande)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def load_clients(self):
        """Charge la liste des clients"""
        try:
            clients = db.execute_query("""
                SELECT id, nom, prenom FROM visiteurs
                ORDER BY nom, prenom
            """)
            
            if clients:
                for client in clients:
                    self.combo_client.addItem(
                        f"{client['prenom']} {client['nom']}",
                        client['id']
                    )
            
            # Si un client_id est passé, le sélectionner
            if self.client_id:
                for i in range(self.combo_client.count()):
                    if self.combo_client.itemData(i) == self.client_id:
                        self.combo_client.setCurrentIndex(i)
                        break
                        
        except Exception as e:
            print(f"Erreur chargement clients: {e}")
    
    def load_demande_data(self):
        """Charge les données de la demande pour modification"""
        if not self.demande_data:
            return
        
        # Client
        client_id = self.demande_data.get('visiteur_id')
        for i in range(self.combo_client.count()):
            if self.combo_client.itemData(i) == client_id:
                self.combo_client.setCurrentIndex(i)
                break
        
        # Type de demande
        type_demande = self.demande_data.get('type_demande', 'Achat')
        index = self.combo_type.findText(type_demande)
        if index >= 0:
            self.combo_type.setCurrentIndex(index)
        
        # Description
        self.input_description.setText(self.demande_data.get('description', ''))
        
        # Commentaires
        self.input_commentaires.setText(self.demande_data.get('commentaires', ''))
    
    def save_demande(self):
        """Enregistre la demande"""
        client_id = self.combo_client.currentData()
        type_demande = self.combo_type.currentText()
        description = self.input_description.toPlainText().strip()
        commentaires = self.input_commentaires.toPlainText().strip()
        
        # Validation
        errors = []
        self.combo_client.setStyleSheet("")
        
        if client_id == -1 or client_id is None:
            errors.append("Client")
            self.combo_client.setStyleSheet("border: 2px solid #EF4444; border-radius: 10px;")
        
        if not type_demande:
            errors.append("Type de demande")
        
        if errors:
            QMessageBox.warning(
                self,
                "⚠️ Champs obligatoires",
                "Veuillez remplir les champs suivants:\n- " + "\n- ".join(errors),
                QMessageBox.StandardButton.Ok
            )
            return
        
        try:
            if self.is_edit_mode:
                # Mise à jour
                db.execute_query("""
                    UPDATE demandes SET
                        visiteur_id = %s,
                        type_demande = %s,
                        description = %s,
                        commentaires = %s
                    WHERE id = %s
                """, (client_id, type_demande, description, commentaires, self.demande_data['id']))
                
                QMessageBox.information(self, "✅ Succès", "Demande modifiée avec succès !", QMessageBox.StandardButton.Ok)
            else:
                # Nouvelle demande
                demande_id = db.insert_and_get_id("""
                    INSERT INTO demandes (
                        visiteur_id, type_demande, description,
                        commentaires, statut, date_creation
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (client_id, type_demande, description,
                      commentaires, 'en_attente', datetime.now()))
                
                QMessageBox.information(self, "✅ Succès", "Demande créée avec succès !", QMessageBox.StandardButton.Ok)
                
                # ====== NOTIFICATION DE DEMANDE AUTOMATIQUE ======
                if demande_id and not self.is_edit_mode:
                    try:
                        # Récupérer les données du client
                        client = db.execute_one(
                            "SELECT nom, prenom, email, telephone FROM visiteurs WHERE id = %s",
                            (client_id,)
                        )
                        
                        if client:
                            demande_data = {
                                'id': demande_id,
                                'type_demande': type_demande,
                                'description': description
                            }
                            send_demande_notification(client, demande_data)
                    except Exception as e:
                        print(f"Erreur envoi notification demande: {e}")
            
            self.demande_saved.emit()
            self.back_to_list.emit()
            
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)