"""
Formulaire d'ajout/modification de client - Style SIGB-CI
SIGB-CI Gestion des Clients
"""
import sys
import os
import re
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QFileDialog, QScrollArea,
    QCheckBox, QTextEdit, QGroupBox, QTabWidget,
    QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.security.encryption import encrypt_image
from src.utils.notifications import send_client_welcome
from src.utils.message_box import MessageBox  # ✅ Import de MessageBox


class ClientForm(QWidget):
    """Formulaire client en pleine page - Style SIGB-CI"""

    back_to_list = Signal()
    client_saved = Signal()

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

    def __init__(self, parent=None, client_data=None):
        super().__init__(parent)

        self.client_data = client_data
        self.is_edit_mode = client_data is not None

        self.recto_image_path = None
        self.verso_image_path = None

        self.services = ["Achat", "Location", "Estimation", "Visite", "Autre"]
        self.selected_services = []

        self.setup_ui()
        self.apply_styles()

        if self.is_edit_mode:
            self.load_client_data()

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
            QLineEdit, QTextEdit, QComboBox {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 14px;
                min-height: 48px;
                background: {self.COLORS['input_bg']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                border-color: {self.COLORS['primary_light']};
                outline: none;
            }}
            QLineEdit[error="true"], QTextEdit[error="true"] {{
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

            /* QTextEdit spécifique */
            QTextEdit {{
                min-height: 70px;
                max-height: 70px;
            }}

            /* QListWidget */
            QListWidget {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 4px;
                background: {self.COLORS['white']};
                min-height: 80px;
                max-height: 120px;
            }}
            QListWidget::item {{
                padding: 8px 12px;
                border-radius: 6px;
                color: {self.COLORS['text']};
                background: transparent;
            }}
            QListWidget::item:hover {{
                background: #F1F5F9;
            }}
            QListWidget::item:selected {{
                background: #EEF2FF;
                color: {self.COLORS['primary']};
            }}
            QListWidget:focus {{
                border-color: {self.COLORS['primary_light']};
            }}

            /* Gestion des onglets */
            QTabWidget::pane {{
                border: 1px solid {self.COLORS['border']};
                border-radius: 12px;
                background: {self.COLORS['bg']};
                padding: 8px;
            }}
            QTabBar::tab {{
                background: #F1F5F9;
                color: {self.COLORS['text_secondary']};
                padding: 8px 18px;
                border: 1px solid {self.COLORS['border']};
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
                font-weight: 500;
                font-size: 13px;
            }}
            QTabBar::tab:selected {{
                background: {self.COLORS['white']};
                color: {self.COLORS['primary']};
                border-bottom: 2px solid {self.COLORS['primary']};
            }}
            QTabBar::tab:hover {{
                background: #EEF2FF;
            }}

            /* === BOUTONS === */
            
            /* Bouton Enregistrer - Vert */
            QPushButton#saveBtn {{
                background-color: #22C55E;
                color: #FFFFFF;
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
                color: #FFFFFF;
            }}
            QPushButton#saveBtn:pressed {{
                background-color: #15803D;
                color: #FFFFFF;
            }}
            QPushButton#saveBtn:disabled {{
                background-color: #A7F3D0;
                color: #F9FAFB;
            }}

            /* Bouton Annuler - Gris */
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

            QPushButton#scanBtn {{
                background: {self.COLORS['white']};
                color: {self.COLORS['text_secondary']};
                border: 2px dashed {self.COLORS['border']};
                border-radius: 12px;
                padding: 12px;
                font-size: 13px;
                font-weight: 500;
                min-height: 48px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#scanBtn:hover {{
                border-color: {self.COLORS['primary']};
                background: #EEF2FF;
                color: {self.COLORS['primary']};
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

            /* GroupBox */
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

            /* Preview images */
            QFrame#imagePreview {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 10px;
                background: {self.COLORS['bg']};
                min-height: 60px;
                min-width: 60px;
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
            
            /* === STYLE POUR LES QMESSAGEBOX === */
            QMessageBox {{
                background-color: {self.COLORS['white']};
                border: 2px solid {self.COLORS['border']};
                border-radius: 16px;
                min-width: 400px;
                padding: 16px;
            }}
            QMessageBox QLabel {{
                color: {self.COLORS['text']};
                background-color: {self.COLORS['white']};
                font-family: 'Segoe UI', Inter, sans-serif;
                font-size: 14px;
                padding: 8px 0;
            }}
            QMessageBox QPushButton {{
                background-color: {self.COLORS['primary']};
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 28px;
                font-weight: 600;
                font-size: 14px;
                min-height: 38px;
                min-width: 100px;
                font-family: 'Segoe UI', Inter, sans-serif;
                margin: 4px 6px;
            }}
            QMessageBox QPushButton:hover {{
                background-color: {self.COLORS['primary_light']};
            }}
            QMessageBox QPushButton:pressed {{
                background-color: {self.COLORS['primary_dark']};
            }}
            QMessageBox QPushButton[text="Annuler"] {{
                background-color: #F1F5F9;
                color: #475569;
                border: 1px solid {self.COLORS['border']};
            }}
            QMessageBox QPushButton[text="Annuler"]:hover {{
                background-color: #E5E7EB;
            }}
            QMessageBox QPushButton[text="No"] {{
                background-color: #F1F5F9;
                color: #475569;
                border: 1px solid {self.COLORS['border']};
            }}
            QMessageBox QPushButton[text="No"]:hover {{
                background-color: #E5E7EB;
            }}
            QMessageBox QPushButton[text="Non"] {{
                background-color: #F1F5F9;
                color: #475569;
                border: 1px solid {self.COLORS['border']};
            }}
            QMessageBox QPushButton[text="Non"]:hover {{
                background-color: #E5E7EB;
            }}
            QMessageBox QPushButton[text="Oui"] {{
                background-color: {self.COLORS['primary']};
                color: white;
                border: none;
            }}
            QMessageBox QPushButton[text="Oui"]:hover {{
                background-color: {self.COLORS['primary_light']};
            }}
            QMessageBox QPushButton[text="Yes"] {{
                background-color: {self.COLORS['primary']};
                color: white;
                border: none;
            }}
            QMessageBox QPushButton[text="Yes"]:hover {{
                background-color: {self.COLORS['primary_light']};
            }}
            QMessageBox QLabel[class="qt-icon-label"] {{
                background-color: transparent;
                padding: 10px;
            }}
            QMessageBox QLabel[text*="Erreur"] {{
                color: {self.COLORS['danger']};
            }}
        """)

    def setup_ui(self):
        self.setObjectName("formContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # === EN-TÊTE ===
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(32, 16, 32, 16)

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
        btn_back.setObjectName("backBtn")
        btn_back.clicked.connect(self.back_to_list.emit)
        header_layout.addWidget(btn_back)

        main_layout.addWidget(header)

        # === ZONE SCROLLABLE ===
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        scroll_layout.setContentsMargins(32, 24, 32, 32)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # === FORMULAIRE ===
        form_group = QGroupBox("📋 Informations personnelles")
        form_layout = QGridLayout(form_group)
        form_layout.setVerticalSpacing(14)
        form_layout.setHorizontalSpacing(24)
        form_layout.setContentsMargins(24, 20, 24, 24)
        form_layout.setColumnStretch(1, 1)

        # Nom
        lbl_nom = QLabel("Nom *")
        lbl_nom.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_nom, 0, 0)

        self.input_nom = QLineEdit()
        self.input_nom.setPlaceholderText("Diallo")
        form_layout.addWidget(self.input_nom, 0, 1)

        # Prénom
        lbl_prenom = QLabel("Prénom *")
        lbl_prenom.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_prenom, 1, 0)

        self.input_prenom = QLineEdit()
        self.input_prenom.setPlaceholderText("Mamadou")
        form_layout.addWidget(self.input_prenom, 1, 1)

        # Email
        lbl_email = QLabel("Email")
        lbl_email.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_email, 2, 0)

        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("mamadou.diallo@exemple.com")
        form_layout.addWidget(self.input_email, 2, 1)

        # Téléphone
        lbl_telephone = QLabel("Téléphone")
        lbl_telephone.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_telephone, 3, 0)

        self.input_telephone = QLineEdit()
        self.input_telephone.setPlaceholderText("07 77 88 99 00")
        form_layout.addWidget(self.input_telephone, 3, 1)

        # Profession
        lbl_profession = QLabel("Profession")
        lbl_profession.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_profession, 4, 0)

        self.input_profession = QLineEdit()
        self.input_profession.setPlaceholderText("Ingénieur, Commerçant, Enseignant...")
        form_layout.addWidget(self.input_profession, 4, 1)

        # Type de pièce
        lbl_type_piece = QLabel("Type de pièce *")
        lbl_type_piece.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_type_piece, 5, 0)

        self.combo_type_piece = QComboBox()
        self.combo_type_piece.addItems(["CNI", "Passeport", "Permis", "Autre"])
        self.combo_type_piece.currentTextChanged.connect(self.on_type_piece_changed)
        form_layout.addWidget(self.combo_type_piece, 5, 1)

        # Numéro de pièce
        lbl_numero_piece = QLabel("Numéro de pièce *")
        lbl_numero_piece.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_numero_piece, 6, 0)

        self.input_numero_piece = QLineEdit()
        self.input_numero_piece.setPlaceholderText("123456789")
        form_layout.addWidget(self.input_numero_piece, 6, 1)

        # Service demandé
        lbl_service = QLabel("Service demandé *")
        lbl_service.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_service, 7, 0)

        service_layout = QVBoxLayout()
        service_layout.setSpacing(4)

        self.list_services = QListWidget()
        self.list_services.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        for service in self.services:
            self.list_services.addItem(service)

        service_layout.addWidget(self.list_services)

        lbl_service_info = QLabel("Sélectionnez un ou plusieurs services (Ctrl+clic)")
        lbl_service_info.setObjectName("infoLabel")
        service_layout.addWidget(lbl_service_info)

        form_layout.addLayout(service_layout, 7, 1)

        # Notes
        lbl_notes = QLabel("Notes")
        lbl_notes.setObjectName("fieldLabel")
        form_layout.addWidget(lbl_notes, 8, 0)

        self.input_notes = QTextEdit()
        self.input_notes.setPlaceholderText("Informations complémentaires...")
        self.input_notes.setMaximumHeight(70)
        form_layout.addWidget(self.input_notes, 8, 1)

        scroll_layout.addWidget(form_group)

        # === SCAN GROUP ===
        scan_group = QGroupBox("📎 Pièce d'identité")
        scan_group_layout = QVBoxLayout(scan_group)
        scan_group_layout.setSpacing(10)
        scan_group_layout.setContentsMargins(24, 16, 24, 20)

        # Checkbox verso
        verso_layout = QHBoxLayout()
        self.check_verso = QCheckBox("Cette pièce possède un verso (CNI, Passeport)")
        self.check_verso.setChecked(True)
        self.check_verso.stateChanged.connect(self.on_verso_toggle)
        verso_layout.addWidget(self.check_verso)
        verso_layout.addStretch()
        scan_group_layout.addLayout(verso_layout)

        # Onglets Recto / Verso
        self.tab_widget = QTabWidget()
        self.tab_widget.setMinimumHeight(160)
        self.tab_widget.setMaximumHeight(180)

        # Recto
        recto_widget = QWidget()
        recto_layout = QVBoxLayout(recto_widget)
        recto_layout.setSpacing(6)
        recto_layout.setContentsMargins(8, 8, 8, 8)

        self.btn_scan_recto = QPushButton("📷 Importer le recto")
        self.btn_scan_recto.setObjectName("scanBtn")
        self.btn_scan_recto.clicked.connect(lambda: self.scan_identity("recto"))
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

        self.btn_scan_verso = QPushButton("📷 Importer le verso")
        self.btn_scan_verso.setObjectName("scanBtn")
        self.btn_scan_verso.clicked.connect(lambda: self.scan_identity("verso"))
        verso_layout_tab.addWidget(self.btn_scan_verso)

        self.verso_preview = QFrame()
        self.verso_preview.setObjectName("imagePreview")
        self.verso_preview.setFixedHeight(70)
        verso_layout_tab.addWidget(self.verso_preview)

        self.tab_widget.addTab(verso_widget_tab, "📄 Verso")
        self.tab_widget.setTabEnabled(1, True)

        scan_group_layout.addWidget(self.tab_widget)

        # Info formats
        scan_info = QLabel("💡 Formats: PNG, JPG, PDF (max 5MB) - Verso optionnel")
        scan_info.setObjectName("infoLabel")
        scan_group_layout.addWidget(scan_info)

        scroll_layout.addWidget(scan_group)

        # === BOUTONS ===
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(14)
        btn_layout.addStretch()

        self.btn_cancel = QPushButton("Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #F1F5F9;
                color: #475569;
                border: none;
                border-radius: 10px;
                padding: 12px 28px;
                font-size: 15px;
                font-weight: 600;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #E2E8F0;
                color: #334155;
            }
        """)
        self.btn_cancel.clicked.connect(self.back_to_list.emit)
        btn_layout.addWidget(self.btn_cancel)

        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.setStyleSheet("""
            QPushButton {
                background-color: #22C55E;
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                padding: 12px 28px;
                font-size: 15px;
                font-weight: 700;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #16A34A;
                color: #FFFFFF;
            }
            QPushButton:pressed {
                background-color: #15803D;
                color: #FFFFFF;
            }
        """)
        self.btn_save.clicked.connect(self.save_client)
        btn_layout.addWidget(self.btn_save)

        scroll_layout.addLayout(btn_layout)
        scroll_layout.addStretch()

        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)

    def on_type_piece_changed(self, type_piece):
        has_verso = type_piece in ["CNI", "Passeport"]

        self.check_verso.setChecked(has_verso)
        self.check_verso.setEnabled(has_verso)

        self.tab_widget.setTabEnabled(1, has_verso)

        if not has_verso:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷 Importer le verso")

    def on_verso_toggle(self, state):
        is_checked = state == Qt.CheckState.Checked
        self.tab_widget.setTabEnabled(1, is_checked)

        if not is_checked:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷 Importer le verso")

    def scan_identity(self, side):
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
            self.btn_scan_recto.setText("🔄 Changer le recto")
        else:
            self.verso_image_path = file_path
            preview_widget = self.verso_preview
            self.btn_scan_verso.setText("🔄 Changer le verso")

        self.display_image_preview(file_path, preview_widget)

    def display_image_preview(self, file_path, preview_widget):
        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            return

        scaled = pixmap.scaled(
            100, 60,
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
        if not self.client_data:
            return

        self.input_nom.setText(self.client_data.get('nom', ''))
        self.input_prenom.setText(self.client_data.get('prenom', ''))
        self.input_email.setText(self.client_data.get('email', ''))
        self.input_telephone.setText(self.client_data.get('telephone', ''))
        self.input_profession.setText(self.client_data.get('profession', ''))

        type_piece = self.client_data.get('type_piece', 'CNI')
        index = self.combo_type_piece.findText(type_piece)
        if index >= 0:
            self.combo_type_piece.setCurrentIndex(index)

        self.input_numero_piece.setText(self.client_data.get('numero_piece', ''))
        self.input_notes.setText(self.client_data.get('notes', ''))

        services = self.client_data.get('services', [])
        if services:
            for i in range(self.list_services.count()):
                item = self.list_services.item(i)
                if item.text() in services:
                    item.setSelected(True)

    def get_selected_services(self):
        selected = []
        for i in range(self.list_services.count()):
            item = self.list_services.item(i)
            if item.isSelected():
                selected.append(item.text())
        return selected

    def clean_phone_number(self, phone):
        if not phone:
            return phone
        cleaned = re.sub(r'[^0-9]', '', phone)
        return cleaned

    def save_client(self):
        nom = self.input_nom.text().strip()
        prenom = self.input_prenom.text().strip()
        email = self.input_email.text().strip()
        telephone = self.clean_phone_number(self.input_telephone.text().strip())
        profession = self.input_profession.text().strip()
        type_piece = self.combo_type_piece.currentText()
        numero_piece = self.input_numero_piece.text().strip()
        notes = self.input_notes.toPlainText().strip()
        services = self.get_selected_services()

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
        if not services:
            errors.append("Service demandé")

        if errors:
            MessageBox.warning(  # ✅ Utilisation de MessageBox
                self,
                "⚠️ Champs obligatoires",
                "Veuillez remplir les champs suivants:\n- " + "\n- ".join(errors)
            )
            return

        if email:
            existing = db.execute_one(
                "SELECT id FROM visiteurs WHERE email = %s AND id != %s",
                (email, self.client_data.get('id', 0) if self.client_data else 0)
            )
            if existing:
                MessageBox.warning(  # ✅ Utilisation de MessageBox
                    self,
                    "Email existant",
                    "Cet email est déjà utilisé."
                )
                self.input_email.setProperty("error", True)
                self.style().polish(self.input_email)
                return

        recto_chiffre = None
        verso_chiffre = None

        if self.recto_image_path:
            try:
                with open(self.recto_image_path, 'rb') as f:
                    recto_chiffre = encrypt_image(f.read())
            except Exception as e:
                MessageBox.warning(  # ✅ Utilisation de MessageBox
                    self,
                    "Erreur",
                    f"Erreur image recto: {str(e)}"
                )
                return

        if self.check_verso.isChecked() and self.verso_image_path:
            try:
                with open(self.verso_image_path, 'rb') as f:
                    verso_chiffre = encrypt_image(f.read())
            except Exception as e:
                MessageBox.warning(  # ✅ Utilisation de MessageBox
                    self,
                    "Erreur",
                    f"Erreur image verso: {str(e)}"
                )
                return

        try:
            if self.is_edit_mode:
                db.execute_query("""
                    UPDATE visiteurs SET
                        nom = %s, prenom = %s, email = %s, telephone = %s,
                        profession = %s,
                        type_piece = %s, numero_piece = %s,
                        piece_identite_chiffree = COALESCE(%s, piece_identite_chiffree),
                        piece_verso_chiffree = COALESCE(%s, piece_verso_chiffree),
                        services = %s,
                        notes = %s
                    WHERE id = %s
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, ','.join(services), notes, self.client_data['id']))

                MessageBox.information(  # ✅ Utilisation de MessageBox
                    self,
                    "✅ Succès",
                    "Client modifié avec succès !"
                )
            else:
                assert auth.current_user is not None
                client_id = db.insert_and_get_id("""
                    INSERT INTO visiteurs (
                        nom, prenom, email, telephone, profession,
                        type_piece, numero_piece,
                        piece_identite_chiffree, piece_verso_chiffree,
                        services, notes, secretaire_id, date_arrivee
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, ','.join(services), notes, auth.current_user.id, datetime.now()))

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
                except Exception as notif_error:
                    print(f"❌ Erreur notification: {notif_error}")

                MessageBox.information(  # ✅ Utilisation de MessageBox
                    self,
                    "✅ Succès",
                    f"Client {prenom} {nom} enregistré !\n\n📧 Un email de bienvenue a été envoyé.\n📱 Un message WhatsApp a également été envoyé."
                )

            self.client_saved.emit()
            self.back_to_list.emit()

        except Exception as e:
            MessageBox.critical(  # ✅ Utilisation de MessageBox
                self,
                "❌ Erreur",
                f"Erreur: {str(e)}"
            )