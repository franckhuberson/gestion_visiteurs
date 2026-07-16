"""
Formulaire d'ajout/modification de client - Pleine page
SIGB-CI Gestion des Clients
"""
import sys
import os
import tempfile
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QFileDialog, QScrollArea,
    QCheckBox, QTextEdit, QGroupBox, QTabWidget
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.security.encryption import encrypt_image, decrypt_image
from src.utils.notifications import send_client_welcome


class ClientForm(QWidget):
    """Formulaire client en pleine page"""
    
    back_to_list = Signal()
    client_saved = Signal()
    
    def __init__(self, parent=None, client_data=None):
        super().__init__(parent)
        
        self.client_data = client_data
        self.is_edit_mode = client_data is not None
        
        self.recto_image_path = None
        self.verso_image_path = None
        self.temp_files = []  # Pour nettoyer les fichiers temporaires
        
        self.setup_ui()
        self.apply_styles()
        
        if self.is_edit_mode:
            self.load_client_data()
    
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
            
            QLineEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 38px;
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
            
            QComboBox {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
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
            
            QPushButton#scanBtn {
                background: #F1F5F9;
                color: #334155;
                border: 2px dashed #CBD5E1;
                border-radius: 10px;
                padding: 10px;
                font-size: 13px;
                font-weight: 500;
                min-height: 50px;
            }
            QPushButton#scanBtn:hover {
                border-color: #4F46E5;
                background: #EEF2FF;
            }
            
            QFrame#imagePreview {
                border: 2px solid #E2E8F0;
                border-radius: 8px;
                background: #F8FAFC;
                min-height: 60px;
                min-width: 60px;
            }
            
            QGroupBox {
                font-weight: 600;
                color: #0F172A;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                padding-top: 14px;
                margin-top: 6px;
                background: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 8px;
                background: #FFFFFF;
            }
            
            QTabWidget::pane {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                background: #F8FAFC;
            }
            QTabBar::tab {
                background: #F1F5F9;
                color: #64748B;
                padding: 6px 16px;
                border: 1px solid #E2E8F0;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
                font-weight: 500;
                font-size: 12px;
            }
            QTabBar::tab:selected {
                background: #FFFFFF;
                color: #4F46E5;
                border-bottom: 2px solid #4F46E5;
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
        
        title = QLabel("👤 Nouveau client" if not self.is_edit_mode else "✏️ Modifier le client")
        title.setObjectName("title")
        header_left.addWidget(title)
        
        subtitle = QLabel("Remplissez les informations du client")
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
        self.input_nom.setPlaceholderText("Diallo")
        grid.addWidget(self.input_nom, 0, 1)
        
        # Prénom
        lbl_prenom = QLabel("Prénom *")
        lbl_prenom.setObjectName("fieldLabel")
        grid.addWidget(lbl_prenom, 1, 0)
        
        self.input_prenom = QLineEdit()
        self.input_prenom.setPlaceholderText("Mamadou")
        grid.addWidget(self.input_prenom, 1, 1)
        
        # Email
        lbl_email = QLabel("Email")
        lbl_email.setObjectName("fieldLabel")
        grid.addWidget(lbl_email, 2, 0)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("mamadou.diallo@exemple.com")
        grid.addWidget(self.input_email, 2, 1)
        
        # Téléphone
        lbl_telephone = QLabel("Téléphone")
        lbl_telephone.setObjectName("fieldLabel")
        grid.addWidget(lbl_telephone, 3, 0)
        
        self.input_telephone = QLineEdit()
        self.input_telephone.setPlaceholderText("07 77 88 99 00")
        grid.addWidget(self.input_telephone, 3, 1)
        
        # Profession (NOUVEAU)
        lbl_profession = QLabel("Profession")
        lbl_profession.setObjectName("fieldLabel")
        grid.addWidget(lbl_profession, 4, 0)
        
        self.input_profession = QLineEdit()
        self.input_profession.setPlaceholderText("Ingénieur, Commerçant, Enseignant...")
        grid.addWidget(self.input_profession, 4, 1)
        
        # Type de pièce
        lbl_type_piece = QLabel("Type de pièce *")
        lbl_type_piece.setObjectName("fieldLabel")
        grid.addWidget(lbl_type_piece, 5, 0)
        
        self.combo_type_piece = QComboBox()
        self.combo_type_piece.addItems(["CNI", "Passeport", "Permis", "Autre"])
        self.combo_type_piece.currentTextChanged.connect(self.on_type_piece_changed)
        grid.addWidget(self.combo_type_piece, 5, 1)
        
        # Numéro de pièce
        lbl_numero_piece = QLabel("Numéro de pièce *")
        lbl_numero_piece.setObjectName("fieldLabel")
        grid.addWidget(lbl_numero_piece, 6, 0)
        
        self.input_numero_piece = QLineEdit()
        self.input_numero_piece.setPlaceholderText("123456789")
        grid.addWidget(self.input_numero_piece, 6, 1)
        
        scroll_layout.addLayout(grid)
        
        # === SECTION SCAN PIÈCE ===
        scan_group = QGroupBox("📎 Pièce d'identité")
        scan_group_layout = QVBoxLayout(scan_group)
        scan_group_layout.setSpacing(8)
        scan_group_layout.setContentsMargins(16, 12, 16, 12)
        
        # Checkbox verso
        verso_layout = QHBoxLayout()
        self.check_verso = QCheckBox("Cette pièce possède un verso (CNI, Passeport)")
        self.check_verso.setChecked(True)
        self.check_verso.stateChanged.connect(self.on_verso_toggle)
        verso_layout.addWidget(self.check_verso)
        verso_layout.addStretch()
        scan_group_layout.addLayout(verso_layout)
        
        # Tabs
        self.tab_widget = QTabWidget()
        self.tab_widget.setMinimumHeight(150)
        self.tab_widget.setMaximumHeight(170)
        
        # Recto
        recto_widget = QWidget()
        recto_layout = QVBoxLayout(recto_widget)
        recto_layout.setSpacing(4)
        recto_layout.setContentsMargins(6, 6, 6, 6)
        
        self.btn_scan_recto = QPushButton("📷  Importer le recto")
        self.btn_scan_recto.setObjectName("scanBtn")
        self.btn_scan_recto.clicked.connect(lambda: self.scan_identity("recto"))
        recto_layout.addWidget(self.btn_scan_recto)
        
        self.recto_preview = QFrame()
        self.recto_preview.setObjectName("imagePreview")
        self.recto_preview.setFixedHeight(60)
        recto_layout.addWidget(self.recto_preview)
        
        self.tab_widget.addTab(recto_widget, "📄 Recto")
        
        # Verso
        verso_widget_tab = QWidget()
        verso_layout_tab = QVBoxLayout(verso_widget_tab)
        verso_layout_tab.setSpacing(4)
        verso_layout_tab.setContentsMargins(6, 6, 6, 6)
        
        self.btn_scan_verso = QPushButton("📷  Importer le verso")
        self.btn_scan_verso.setObjectName("scanBtn")
        self.btn_scan_verso.clicked.connect(lambda: self.scan_identity("verso"))
        verso_layout_tab.addWidget(self.btn_scan_verso)
        
        self.verso_preview = QFrame()
        self.verso_preview.setObjectName("imagePreview")
        self.verso_preview.setFixedHeight(60)
        verso_layout_tab.addWidget(self.verso_preview)
        
        self.tab_widget.addTab(verso_widget_tab, "📄 Verso")
        self.tab_widget.setTabEnabled(1, True)
        
        scan_group_layout.addWidget(self.tab_widget)
        
        scan_info = QLabel("💡 Formats: PNG, JPG, PDF (max 5MB) - Verso optionnel")
        scan_info.setStyleSheet("color: #94A3B8; font-size: 11px;")
        scan_group_layout.addWidget(scan_info)
        
        scroll_layout.addWidget(scan_group)
        
        # === BOUTONS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()
        
        self.btn_cancel = QPushButton("❌ Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.clicked.connect(self.back_to_list.emit)
        
        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.clicked.connect(self.save_client)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def on_type_piece_changed(self, type_piece):
        """Gère le changement de type de pièce"""
        has_verso = type_piece in ["CNI", "Passeport"]
        
        self.check_verso.setChecked(has_verso)
        self.check_verso.setEnabled(has_verso)
        
        self.tab_widget.setTabEnabled(1, has_verso)
        
        if not has_verso:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷  Importer le verso")
    
    def on_verso_toggle(self, state):
        """Gère l'activation/désactivation du verso"""
        is_checked = state == Qt.CheckState.Checked
        self.tab_widget.setTabEnabled(1, is_checked)
        
        if not is_checked:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷  Importer le verso")
    
    def scan_identity(self, side):
        """Ouvre le dialogue de sélection de fichier"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"Sélectionner la pièce - {side}",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp);;PDF (*.pdf)"
        )
        
        if not file_path:
            return
        
        if side == "recto":
            self.recto_image_path = file_path
            preview_widget = self.recto_preview
            self.btn_scan_recto.setText("🔄  Changer le recto")
        else:
            self.verso_image_path = file_path
            preview_widget = self.verso_preview
            self.btn_scan_verso.setText("🔄  Changer le verso")
        
        self.display_image_preview(file_path, preview_widget)
    
    def display_image_preview(self, file_path, preview_widget):
        """Affiche l'aperçu de l'image"""
        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            return
        
        scaled = pixmap.scaled(
            100, 50,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        label = QLabel()
        label.setPixmap(scaled)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.clear_preview(preview_widget)
        
        layout = QVBoxLayout(preview_widget)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.addWidget(label)
        preview_widget.setLayout(layout)
    
    def clear_preview(self, side_or_widget):
        """Nettoie la prévisualisation"""
        if isinstance(side_or_widget, str):
            widget = self.recto_preview if side_or_widget == "recto" else self.verso_preview
        else:
            widget = side_or_widget
        
        if widget.layout():
            while widget.layout().count():
                item = widget.layout().takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
    
    def load_client_data(self):
        """Charge les données du client pour modification"""
        if not self.client_data:
            return
        
        # === CHARGER LES CHAMPS TEXTE ===
        self.input_nom.setText(self.client_data.get('nom', ''))
        self.input_prenom.setText(self.client_data.get('prenom', ''))
        self.input_email.setText(self.client_data.get('email', ''))
        self.input_telephone.setText(self.client_data.get('telephone', ''))
        self.input_profession.setText(self.client_data.get('profession', ''))
        
        # Type de pièce
        type_piece = self.client_data.get('type_piece', 'CNI')
        index = self.combo_type_piece.findText(type_piece)
        if index >= 0:
            self.combo_type_piece.setCurrentIndex(index)
        
        # === NUMÉRO DE PIÈCE ===
        self.input_numero_piece.setText(self.client_data.get('numero_piece', ''))
        
        # === CHARGER LES IMAGES (RECTO ET VERSO) ===
        try:
            # Charger le recto
            recto_chiffre = self.client_data.get('piece_identite_chiffree')
            if recto_chiffre:
                try:
                    image_data = decrypt_image(recto_chiffre)
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
                    temp_file.write(image_data)
                    temp_file.close()
                    self.temp_files.append(temp_file.name)
                    self.recto_image_path = temp_file.name
                    self.display_image_preview(temp_file.name, self.recto_preview)
                    self.btn_scan_recto.setText("🔄  Changer le recto")
                except Exception as e:
                    print(f"Erreur chargement recto: {e}")
            
            # Charger le verso
            verso_chiffre = self.client_data.get('piece_verso_chiffree')
            if verso_chiffre:
                try:
                    image_data = decrypt_image(verso_chiffre)
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
                    temp_file.write(image_data)
                    temp_file.close()
                    self.temp_files.append(temp_file.name)
                    self.verso_image_path = temp_file.name
                    # Activer l'onglet verso
                    self.tab_widget.setTabEnabled(1, True)
                    self.check_verso.setChecked(True)
                    self.display_image_preview(temp_file.name, self.verso_preview)
                    self.btn_scan_verso.setText("🔄  Changer le verso")
                except Exception as e:
                    print(f"Erreur chargement verso: {e}")
                    
        except Exception as e:
            print(f"Erreur chargement images: {e}")
    
    def __del__(self):
        """Nettoyer les fichiers temporaires"""
        for file_path in self.temp_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
    
    def save_client(self):
        """Enregistre le client"""
        nom = self.input_nom.text().strip()
        prenom = self.input_prenom.text().strip()
        email = self.input_email.text().strip()
        telephone = self.input_telephone.text().strip()
        profession = self.input_profession.text().strip()
        type_piece = self.combo_type_piece.currentText()
        numero_piece = self.input_numero_piece.text().strip()
        
        # Validation
        errors = []
        self.input_nom.setProperty("error", False)
        self.input_prenom.setProperty("error", False)
        self.input_numero_piece.setProperty("error", False)
        self.style().polish(self.input_nom)
        self.style().polish(self.input_prenom)
        self.style().polish(self.input_numero_piece)
        
        if not nom:
            errors.append("Nom")
            self.input_nom.setProperty("error", True)
            self.style().polish(self.input_nom)
        if not prenom:
            errors.append("Prénom")
            self.input_prenom.setProperty("error", True)
            self.style().polish(self.input_prenom)
        if not numero_piece:
            errors.append("Numéro de pièce")
            self.input_numero_piece.setProperty("error", True)
            self.style().polish(self.input_numero_piece)
        
        if errors:
            QMessageBox.warning(
                self,
                "⚠️ Champs obligatoires",
                "Veuillez remplir les champs suivants:\n- " + "\n- ".join(errors),
                QMessageBox.StandardButton.Ok
            )
            return
        
        # Vérifier email
        if email:
            existing = db.execute_one(
                "SELECT id FROM visiteurs WHERE email = %s AND id != %s",
                (email, self.client_data.get('id', 0) if self.client_data else 0)
            )
            if existing:
                QMessageBox.warning(self, "Email existant", "Cet email est déjà utilisé.", QMessageBox.StandardButton.Ok)
                self.input_email.setProperty("error", True)
                self.style().polish(self.input_email)
                return
        
        # Traiter les images
        recto_chiffre = None
        verso_chiffre = None
        
        if self.recto_image_path:
            try:
                with open(self.recto_image_path, 'rb') as f:
                    recto_chiffre = encrypt_image(f.read())
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur image recto: {str(e)}", QMessageBox.StandardButton.Ok)
                return
        
        if self.check_verso.isChecked() and self.verso_image_path:
            try:
                with open(self.verso_image_path, 'rb') as f:
                    verso_chiffre = encrypt_image(f.read())
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur image verso: {str(e)}", QMessageBox.StandardButton.Ok)
                return
        
        try:
            if self.is_edit_mode:
                db.execute_query("""
                    UPDATE visiteurs SET
                        nom = %s, prenom = %s, email = %s, telephone = %s,
                        profession = %s,
                        type_piece = %s, numero_piece = %s,
                        piece_identite_chiffree = COALESCE(%s, piece_identite_chiffree),
                        piece_verso_chiffree = COALESCE(%s, piece_verso_chiffree)
                    WHERE id = %s
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, self.client_data['id']))
                
                QMessageBox.information(self, "✅ Succès", "Client modifié avec succès !", QMessageBox.StandardButton.Ok)
            else:
                client_id = db.insert_and_get_id("""
                    INSERT INTO visiteurs (
                        nom, prenom, email, telephone, profession,
                        type_piece, numero_piece,
                        piece_identite_chiffree, piece_verso_chiffree,
                        secretaire_id, date_arrivee
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, auth.current_user.id, datetime.now()))
                
                QMessageBox.information(self, "✅ Succès", f"Client {prenom} {nom} enregistré !", QMessageBox.StandardButton.Ok)
                
                # ====== NOTIFICATION DE BIENVENUE AUTOMATIQUE ======
                if client_id and not self.is_edit_mode:
                    try:
                        client_data = {
                            'id': client_id,
                            'nom': nom,
                            'prenom': prenom,
                            'email': email,
                            'telephone': telephone,
                            'profession': profession
                        }
                        send_client_welcome(client_data)
                    except Exception as e:
                        print(f"Erreur envoi notification bienvenue: {e}")
            
            self.client_saved.emit()
            self.back_to_list.emit()
            
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)