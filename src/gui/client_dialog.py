"""
Dialogue d'ajout de client - SIGB-CI Gestion des Clients
Design moderne avec scroll, recto/verso intégré
"""
import sys
import os
from datetime import datetime

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QFileDialog, QScrollArea,
    QWidget, QGroupBox, QTextEdit,
    QTabWidget, QCheckBox, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QFont

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.security.encryption import encrypt_image


class ClientDialog(QDialog):
    """Dialogue d'ajout de client moderne avec scroll"""
    
    def __init__(self, parent=None, client_data=None):
        super().__init__(parent)
        
        self.client_data = client_data
        self.is_edit_mode = client_data is not None
        
        # Données des pièces
        self.recto_image_path = None
        self.verso_image_path = None
        
        self.setWindowTitle("➕ Nouveau client" if not self.is_edit_mode else "✏️ Modifier le client")
        self.setMinimumSize(800, 600)
        self.resize(850, 650)
        self.setModal(True)
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
        
        if self.is_edit_mode:
            self.load_client_data()
    
    def center_window(self):
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background: #F8FAFC;
                border-radius: 16px;
            }
            
            /* En-tête */
            QLabel#title {
                font-size: 22px;
                font-weight: 700;
                color: #0F172A;
                background: transparent;
            }
            QLabel#subtitle {
                font-size: 14px;
                color: #64748B;
                background: transparent;
            }
            
            /* Champs */
            QLabel#fieldLabel {
                font-weight: 600;
                color: #334155;
                font-size: 13px;
                background: transparent;
            }
            
            QLineEdit, QTextEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 40px;
                background: #FFFFFF;
                color: #0F172A;
                selection-background-color: #EEF2FF;
            }
            QLineEdit:focus, QTextEdit:focus {
                border-color: #4F46E5;
                background: #FFFFFF;
            }
            QLineEdit[error="true"] {
                border-color: #EF4444;
                background: #FEF2F2;
            }
            
            /* ComboBox - sans bleu */
            QComboBox {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 8px 14px;
                font-size: 14px;
                min-height: 40px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QComboBox:hover {
                border-color: #94A3B8;
            }
            QComboBox:focus, QComboBox:on {
                border-color: #4F46E5;
                background: #FFFFFF;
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
                selection-background-color: #EEF2FF;
                selection-color: #4F46E5;
                padding: 4px;
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                color: #0F172A;
                background: transparent;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #F1F5F9;
            }
            QComboBox QAbstractItemView::item:selected {
                background: #EEF2FF;
                color: #4F46E5;
            }
            
            /* Boutons */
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
            
            /* Boutons scan */
            QPushButton#scanBtn {
                background: #F1F5F9;
                color: #334155;
                border: 2px dashed #CBD5E1;
                border-radius: 10px;
                padding: 12px;
                font-size: 13px;
                font-weight: 500;
                min-height: 60px;
            }
            QPushButton#scanBtn:hover {
                border-color: #4F46E5;
                background: #EEF2FF;
            }
            
            /* Prévisualisation image */
            QFrame#imagePreview {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                background: #F8FAFC;
                min-height: 80px;
                min-width: 80px;
            }
            
            /* GroupBox */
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
            
            /* Tabs */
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
            QTabBar::tab:hover {
                background: #EEF2FF;
            }
            
            /* Checkbox */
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
            
            /* Scroll */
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
            
            /* Séparateur */
            QFrame#divider {
                background: #E2E8F0;
                border: none;
            }
            
            /* Zone obligatoire */
            QLabel#required {
                color: #EF4444;
                font-size: 12px;
                background: transparent;
            }
            
            /* Info scan */
            QLabel#scanInfo {
                color: #94A3B8;
                font-size: 11px;
                background: transparent;
            }
        """)
    
    def setup_ui(self):
        """Configure l'interface du formulaire"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(12)
        
        # === EN-TÊTE ===
        header_layout = QHBoxLayout()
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
        
        required = QLabel("* Champs obligatoires")
        required.setObjectName("required")
        header_layout.addWidget(required)
        
        main_layout.addLayout(header_layout)
        
        # Séparateur
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        main_layout.addWidget(divider)
        
        # === ZONE SCROLLABLE ===
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(12)
        scroll_layout.setContentsMargins(0, 4, 0, 4)
        
        # === GRILLE FORMULAIRE (2 colonnes) ===
        grid = QGridLayout()
        grid.setVerticalSpacing(12)
        grid.setHorizontalSpacing(16)
        grid.setColumnStretch(1, 1)
        
        # Ligne 0: Nom
        lbl_nom = QLabel("Nom *")
        lbl_nom.setObjectName("fieldLabel")
        grid.addWidget(lbl_nom, 0, 0)
        
        self.input_nom = QLineEdit()
        self.input_nom.setPlaceholderText("Diallo")
        self.input_nom.setMinimumHeight(38)
        grid.addWidget(self.input_nom, 0, 1)
        
        # Ligne 1: Prénom
        lbl_prenom = QLabel("Prénom *")
        lbl_prenom.setObjectName("fieldLabel")
        grid.addWidget(lbl_prenom, 1, 0)
        
        self.input_prenom = QLineEdit()
        self.input_prenom.setPlaceholderText("Mamadou")
        self.input_prenom.setMinimumHeight(38)
        grid.addWidget(self.input_prenom, 1, 1)
        
        # Ligne 2: Email
        lbl_email = QLabel("Email")
        lbl_email.setObjectName("fieldLabel")
        grid.addWidget(lbl_email, 2, 0)
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("mamadou.diallo@exemple.com")
        self.input_email.setMinimumHeight(38)
        grid.addWidget(self.input_email, 2, 1)
        
        # Ligne 3: Téléphone
        lbl_telephone = QLabel("Téléphone")
        lbl_telephone.setObjectName("fieldLabel")
        grid.addWidget(lbl_telephone, 3, 0)
        
        self.input_telephone = QLineEdit()
        self.input_telephone.setPlaceholderText("07 77 88 99 00")
        self.input_telephone.setMinimumHeight(38)
        grid.addWidget(self.input_telephone, 3, 1)
        
        # Ligne 4: Type de pièce
        lbl_type_piece = QLabel("Type de pièce *")
        lbl_type_piece.setObjectName("fieldLabel")
        grid.addWidget(lbl_type_piece, 4, 0)
        
        self.combo_type_piece = QComboBox()
        self.combo_type_piece.addItems(["CNI", "Passeport", "Permis", "Autre"])
        self.combo_type_piece.setMinimumHeight(38)
        self.combo_type_piece.currentTextChanged.connect(self.on_type_piece_changed)
        # Style pour éviter le bleu
        self.combo_type_piece.setStyleSheet("""
            QComboBox {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 8px 14px;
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
                outline: none;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                color: #0F172A;
                background: transparent;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #F1F5F9;
            }
            QComboBox QAbstractItemView::item:selected {
                background: #EEF2FF;
                color: #4F46E5;
            }
        """)
        grid.addWidget(self.combo_type_piece, 4, 1)
        
        # Ligne 5: Numéro de pièce
        lbl_numero_piece = QLabel("Numéro de pièce *")
        lbl_numero_piece.setObjectName("fieldLabel")
        grid.addWidget(lbl_numero_piece, 5, 0)
        
        self.input_numero_piece = QLineEdit()
        self.input_numero_piece.setPlaceholderText("123456789")
        self.input_numero_piece.setMinimumHeight(38)
        grid.addWidget(self.input_numero_piece, 5, 1)
        
        # Ligne 6: Notes
        lbl_notes = QLabel("Notes")
        lbl_notes.setObjectName("fieldLabel")
        grid.addWidget(lbl_notes, 6, 0)
        
        self.input_notes = QTextEdit()
        self.input_notes.setPlaceholderText("Informations complémentaires...")
        self.input_notes.setMaximumHeight(60)
        grid.addWidget(self.input_notes, 6, 1)
        
        scroll_layout.addLayout(grid)
        
        # === SECTION SCAN PIÈCE ===
        scan_group = QGroupBox("📎 Pièce d'identité")
        
        scan_group_layout = QVBoxLayout(scan_group)
        scan_group_layout.setSpacing(10)
        scan_group_layout.setContentsMargins(16, 14, 16, 14)
        
        # Checkbox verso
        verso_layout = QHBoxLayout()
        self.check_verso = QCheckBox("Cette pièce possède un verso (CNI, Passeport)")
        self.check_verso.stateChanged.connect(self.on_verso_toggle)
        verso_layout.addWidget(self.check_verso)
        verso_layout.addStretch()
        scan_group_layout.addLayout(verso_layout)
        
        # Tabs
        self.tab_widget = QTabWidget()
        self.tab_widget.setMinimumHeight(160)
        self.tab_widget.setMaximumHeight(200)
        
        # Recto
        recto_widget = QWidget()
        recto_layout = QVBoxLayout(recto_widget)
        recto_layout.setSpacing(6)
        recto_layout.setContentsMargins(8, 8, 8, 8)
        
        self.btn_scan_recto = QPushButton("📷  Importer le recto")
        self.btn_scan_recto.setObjectName("scanBtn")
        self.btn_scan_recto.clicked.connect(lambda: self.scan_identity("recto"))
        self.btn_scan_recto.setMinimumHeight(50)
        recto_layout.addWidget(self.btn_scan_recto)
        
        self.recto_preview = QFrame()
        self.recto_preview.setObjectName("imagePreview")
        self.recto_preview.setFixedHeight(70)
        recto_layout.addWidget(self.recto_preview)
        
        self.tab_widget.addTab(recto_widget, "📄 Recto")
        
        # Verso
        verso_widget_tab = QWidget()
        verso_layout_tab = QVBoxLayout(verso_widget_tab)
        verso_layout_tab.setSpacing(6)
        verso_layout_tab.setContentsMargins(8, 8, 8, 8)
        
        self.btn_scan_verso = QPushButton("📷  Importer le verso")
        self.btn_scan_verso.setObjectName("scanBtn")
        self.btn_scan_verso.clicked.connect(lambda: self.scan_identity("verso"))
        self.btn_scan_verso.setMinimumHeight(50)
        verso_layout_tab.addWidget(self.btn_scan_verso)
        
        self.verso_preview = QFrame()
        self.verso_preview.setObjectName("imagePreview")
        self.verso_preview.setFixedHeight(70)
        verso_layout_tab.addWidget(self.verso_preview)
        
        self.tab_widget.addTab(verso_widget_tab, "📄 Verso")
        self.tab_widget.setTabEnabled(1, False)
        
        scan_group_layout.addWidget(self.tab_widget)
        
        # Info
        scan_info = QLabel("💡 Formats: PNG, JPG, PDF (max 5MB)")
        scan_info.setObjectName("scanInfo")
        scan_group_layout.addWidget(scan_info)
        
        scroll_layout.addWidget(scan_group)
        
        # === BOUTONS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()
        
        self.btn_cancel = QPushButton("❌ Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.clicked.connect(self.reject)
        
        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.clicked.connect(self.save_client)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        
        scroll_layout.addLayout(btn_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def on_type_piece_changed(self, type_piece: str):
        """Gère le changement de type de pièce"""
        has_verso = type_piece in ["CNI", "Passeport"]
        self.check_verso.setChecked(has_verso)
        self.check_verso.setEnabled(has_verso)
        
        if not has_verso:
            self.tab_widget.setTabEnabled(1, False)
            self.verso_image_path = None
            self.clear_preview("verso")
    
    def on_verso_toggle(self, state):
        """Gère l'activation/désactivation du verso"""
        is_checked = state == Qt.CheckState.Checked
        self.tab_widget.setTabEnabled(1, is_checked)
        
        if not is_checked:
            self.verso_image_path = None
            self.clear_preview("verso")
    
    def scan_identity(self, side: str):
        """Ouvre le dialogue de sélection de fichier"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"Sélectionner la pièce d'identité - {side}",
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
    
    def display_image_preview(self, file_path: str, preview_widget: QFrame):
        """Affiche l'aperçu de l'image"""
        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            return
        
        scaled = pixmap.scaled(
            120, 60,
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
        """Charge les données du client"""
        if not self.client_data:
            return
        
        self.input_nom.setText(self.client_data.get('nom', ''))
        self.input_prenom.setText(self.client_data.get('prenom', ''))
        self.input_email.setText(self.client_data.get('email', ''))
        self.input_telephone.setText(self.client_data.get('telephone', ''))
        
        type_piece = self.client_data.get('type_piece', 'CNI')
        index = self.combo_type_piece.findText(type_piece)
        if index >= 0:
            self.combo_type_piece.setCurrentIndex(index)
        
        self.input_numero_piece.setText(self.client_data.get('numero_piece', ''))
        self.input_notes.setText(self.client_data.get('notes', ''))
    
    def save_client(self):
        """Enregistre le client"""
        nom = self.input_nom.text().strip()
        prenom = self.input_prenom.text().strip()
        email = self.input_email.text().strip()
        telephone = self.input_telephone.text().strip()
        type_piece = self.combo_type_piece.currentText()
        numero_piece = self.input_numero_piece.text().strip()
        notes = self.input_notes.toPlainText().strip()
        
        # Validation
        errors = []
        self.input_nom.setProperty("error", False)
        self.input_prenom.setProperty("error", False)
        self.input_numero_piece.setProperty("error", False)
        
        if not nom:
            errors.append("Nom")
            self.input_nom.setProperty("error", True)
        if not prenom:
            errors.append("Prénom")
            self.input_prenom.setProperty("error", True)
        if not numero_piece:
            errors.append("Numéro de pièce")
            self.input_numero_piece.setProperty("error", True)
        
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
        
        if self.verso_image_path:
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
                        type_piece = %s, numero_piece = %s,
                        piece_identite_chiffree = COALESCE(%s, piece_identite_chiffree),
                        piece_verso_chiffree = COALESCE(%s, piece_verso_chiffree),
                        notes = %s
                    WHERE id = %s
                """, (nom, prenom, email, telephone, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, notes, self.client_data['id']))
                
                QMessageBox.information(self, "✅ Succès", "Client modifié avec succès !", QMessageBox.StandardButton.Ok)
            else:
                db.insert_and_get_id("""
                    INSERT INTO visiteurs (
                        nom, prenom, email, telephone, type_piece, numero_piece,
                        piece_identite_chiffree, piece_verso_chiffree, notes,
                        secretaire_id, date_arrivee
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (nom, prenom, email, telephone, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, notes, auth.current_user.id, datetime.now()))
                
                QMessageBox.information(self, "✅ Succès", f"Client {prenom} {nom} enregistré !", QMessageBox.StandardButton.Ok)
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.reject()
        elif event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                self.save_client()
        super().keyPressEvent(event)