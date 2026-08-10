"""
Formulaire d'ajout/modification de client - Pleine page
SIGB-CI Gestion des Clients
"""
import sys
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QComboBox,
    QFrame, QMessageBox, QFileDialog, QScrollArea,
    QCheckBox, QGroupBox, QTabWidget
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.security.auth import auth
from src.utils.notifications import send_client_welcome
from src.gui.style import get_app_theme


class ClientForm(QWidget):
    """Formulaire client en pleine page"""

    COLORS = get_app_theme()
    COLORS.update({
        'card_bg': '#FFFFFF',
        'shadow': 'rgba(15, 23, 42, 0.08)',
    })

    back_to_list = Signal()
    client_saved = Signal()

    def __init__(self, parent=None, client_data: Optional[Dict[str, Any]] = None):
        super().__init__(parent)

        self.client_data = client_data
        self.is_edit_mode = client_data is not None
        self.client_id = client_data.get('id') if client_data else None

        self.recto_image_path: Optional[str] = None
        self.verso_image_path: Optional[str] = None
        self.recto_saved_path: Optional[str] = None
        self.verso_saved_path: Optional[str] = None

        # Dossier des photos
        self.photos_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'photos'
        self.photos_dir.mkdir(parents=True, exist_ok=True)

        self.setup_ui()
        self.apply_styles()

        if self.is_edit_mode:
            self.load_client_data()

    def apply_styles(self):
        colors = self.COLORS
        self.setStyleSheet(f"""
            QWidget#formContainer {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #F8FAFC, stop:1 #F3F6FB);
                border: 1px solid #E2E8F0;
                border-radius: 24px;
            }}
            QFrame#headerCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #FFFFFF, stop:1 #F8FAFC);
                border: 1px solid #E2E8F0;
                border-radius: 20px;
                padding: 18px 22px;
            }}
            QFrame#contentCard {{
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 20px;
                padding: 22px;
            }}
            QFrame#sectionCard {{
                background: #FCFDFF;
                border: 1px solid #E2E8F0;
                border-radius: 16px;
                padding: 16px;
            }}

            QLabel#title {{
                font-size: 24px;
                font-weight: 700;
                color: {colors['text']};
                letter-spacing: -0.3px;
            }}
            QLabel#subtitle, QLabel#infoLabel, QLabel#formHint {{
                font-size: 14px;
                color: {colors['text_secondary']};
            }}
            QLabel#formHint {{
                padding-top: 3px;
                font-size: 12px;
            }}
            QLabel#fieldLabel {{
                font-weight: 600;
                color: {colors['text']};
                font-size: 13px;
                background: transparent;
                padding-bottom: 2px;
            }}

            QLineEdit, QComboBox, QTextEdit {{
                border: 1px solid #D7E2EE;
                border-radius: 14px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 46px;
                background: #F8FBFF;
                color: {colors['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
                selection-background-color: #BFDBFE;
            }}
            QLineEdit:hover, QComboBox:hover, QTextEdit:hover {{
                border-color: #AFC4DA;
                background: #FCFDFF;
            }}
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
                border: 2px solid {colors['primary']};
                background: white;
                outline: none;
            }}
            QLineEdit[error="true"] {{
                border-color: {colors['danger']};
                background: #FEF2F2;
            }}

            QComboBox {{
                padding-right: 36px;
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
                border-top: 6px solid {colors['text_secondary']};
                margin-right: 10px;
            }}
            QComboBox QAbstractItemView {{
                background: {colors['white']};
                border: 1px solid {colors['border']};
                border-radius: 12px;
                padding: 4px;
            }}
            QComboBox QAbstractItemView::item {{
                padding: 8px 12px;
                border-radius: 6px;
                color: {colors['text']};
            }}
            QComboBox QAbstractItemView::item:hover {{
                background: #F1F5F9;
            }}
            QComboBox QAbstractItemView::item:selected {{
                background: #EEF2FF;
                color: {colors['primary']};
            }}

            QPushButton#saveBtn {{
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 9px 16px;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
                font-weight: 600;
            }}
            QPushButton#saveBtn:hover {{
                background-color: #3B82F6;
            }}
            QPushButton#saveBtn:pressed {{
                background-color: #1D4ED8;
            }}

            QPushButton#cancelBtn, QPushButton#backBtn {{
                background-color: #F1F5F9;
                color: #475569;
                border: 1px solid #E5E7EB;
                border-radius: 10px;
                padding: 9px 16px;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
                font-weight: 600;
            }}
            QPushButton#cancelBtn:hover, QPushButton#backBtn:hover {{
                background-color: #E2E8F0;
                color: #334155;
            }}

            QPushButton#scanBtn {{
                background: {colors['primary']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 16px;
                font-size: 13px;
                font-weight: 600;
                min-height: 44px;
            }}
            QPushButton#scanBtn:hover {{
                background: {colors['primary_light']};
            }}

            QPushButton#scanRectoBtn, QPushButton#scanVersoBtn {{
                background: #111111;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 16px;
                font-size: 13px;
                font-weight: 600;
                min-height: 44px;
            }}
            QPushButton#scanRectoBtn:hover, QPushButton#scanVersoBtn:hover {{
                background: #000000;
            }}
            QPushButton#scanRectoBtn:pressed, QPushButton#scanVersoBtn:pressed {{
                background: #1f2937;
            }}

            QFrame#imagePreview {{
                border: 2px solid {colors['border']};
                border-radius: 8px;
                background: {colors['bg']};
                min-height: 60px;
                min-width: 60px;
            }}

            QGroupBox {{
                font-weight: 600;
                color: {colors['text']};
                border: 1px solid {colors['border']};
                border-radius: 12px;
                padding-top: 14px;
                margin-top: 6px;
                background: {colors['white']};
            }}

            QLabel#fieldLabel {{
                font-weight: 600;
                color: {colors['text']};
            }}
            QLabel#fieldLabel[required="true"] {{
                color: {colors['text']};
            }}
            QLabel#fieldLabel[required="true"]::text {{
                color: #EF4444;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 8px;
                background: {colors['white']};
            }}

            QTabWidget::pane {{
                border: 1px solid {colors['border']};
                border-radius: 12px;
                background: {colors['bg']};
            }}
            QTabBar::tab {{
                background: #F1F5F9;
                color: {colors['text_secondary']};
                padding: 6px 16px;
                border: 1px solid {colors['border']};
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
                font-weight: 500;
                font-size: 12px;
            }}
            QTabBar::tab:selected {{
                background: {colors['white']};
                color: {colors['primary']};
                border-bottom: 2px solid {colors['primary']};
            }}

            QCheckBox {{
                color: {colors['text']};
                font-weight: 500;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid #CBD5E1;
                border-radius: 4px;
                background: {colors['white']};
            }}
            QCheckBox::indicator:checked {{
                background: {colors['primary']};
                border-color: {colors['primary']};
            }}

            QFrame#divider {{
                background: {colors['border']};
                border: none;
            }}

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
        """)

    def _style_input_widget(self, widget):
        widget_class = type(widget).__name__
        widget.setStyleSheet(f"""
            {widget_class} {{
                border: 1px solid #D7E2EE;
                border-radius: 14px;
                padding: 10px 14px;
                min-height: 46px;
                background: #F8FBFF;
                color: #111827;
                font-size: 14px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            {widget_class}:focus {{
                border: 2px solid #2563EB;
                background: white;
                outline: none;
            }}
        """)

    def setup_ui(self):
        self.setObjectName("formContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("headerCard")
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

        hint = QLabel("Les champs marqués d'un * sont obligatoires.")
        hint.setObjectName("formHint")
        header_left.addWidget(hint)

        header_layout.addLayout(header_left)
        header_layout.addStretch()

        btn_back = QPushButton("← Retour")
        btn_back.setObjectName("backBtn")
        btn_back.clicked.connect(self.back_to_list.emit)
        header_layout.addWidget(btn_back)

        main_layout.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")

        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(16)
        scroll_layout.setContentsMargins(24, 20, 24, 20)

        content_card = QFrame()
        content_card.setObjectName("contentCard")
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(16)

        grid = QGridLayout()
        grid.setVerticalSpacing(12)
        grid.setHorizontalSpacing(20)
        grid.setColumnStretch(1, 1)

        lbl_nom = QLabel("Nom <span style='color:#EF4444;'>*</span>")
        lbl_nom.setObjectName("fieldLabel")
        lbl_nom.setProperty("required", True)
        grid.addWidget(lbl_nom, 0, 0)

        self.input_nom = QLineEdit()
        self.input_nom.setPlaceholderText("Diallo")
        self._style_input_widget(self.input_nom)
        grid.addWidget(self.input_nom, 0, 1)

        lbl_prenom = QLabel("Prénom <span style='color:#EF4444;'>*</span>")
        lbl_prenom.setObjectName("fieldLabel")
        lbl_prenom.setProperty("required", True)
        grid.addWidget(lbl_prenom, 1, 0)

        self.input_prenom = QLineEdit()
        self.input_prenom.setPlaceholderText("Mamadou")
        self._style_input_widget(self.input_prenom)
        grid.addWidget(self.input_prenom, 1, 1)

        lbl_email = QLabel("Email")
        lbl_email.setObjectName("fieldLabel")
        grid.addWidget(lbl_email, 2, 0)

        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("mamadou.diallo@exemple.com")
        self._style_input_widget(self.input_email)
        grid.addWidget(self.input_email, 2, 1)

        lbl_telephone = QLabel("Téléphone")
        lbl_telephone.setObjectName("fieldLabel")
        grid.addWidget(lbl_telephone, 3, 0)

        self.input_telephone = QLineEdit()
        self.input_telephone.setPlaceholderText("07 77 88 99 00")
        self._style_input_widget(self.input_telephone)
        grid.addWidget(self.input_telephone, 3, 1)

        lbl_profession = QLabel("Profession")
        lbl_profession.setObjectName("fieldLabel")
        grid.addWidget(lbl_profession, 4, 0)

        self.input_profession = QLineEdit()
        self.input_profession.setPlaceholderText("Ingénieur, Commerçant, Enseignant...")
        self._style_input_widget(self.input_profession)
        grid.addWidget(self.input_profession, 4, 1)

        lbl_type_piece = QLabel("Type de pièce <span style='color:#EF4444;'>*</span>")
        lbl_type_piece.setObjectName("fieldLabel")
        lbl_type_piece.setProperty("required", True)
        grid.addWidget(lbl_type_piece, 5, 0)

        self.combo_type_piece = QComboBox()
        self.combo_type_piece.addItems(["CNI", "Passeport", "Permis", "Autre"])
        self.combo_type_piece.currentTextChanged.connect(self.on_type_piece_changed)
        self._style_input_widget(self.combo_type_piece)
        grid.addWidget(self.combo_type_piece, 5, 1)

        lbl_numero_piece = QLabel("Numéro de pièce <span style='color:#EF4444;'>*</span>")
        lbl_numero_piece.setObjectName("fieldLabel")
        lbl_numero_piece.setProperty("required", True)
        grid.addWidget(lbl_numero_piece, 6, 0)

        self.input_numero_piece = QLineEdit()
        self.input_numero_piece.setPlaceholderText("CI1234567")
        self._style_input_widget(self.input_numero_piece)
        grid.addWidget(self.input_numero_piece, 6, 1)

        content_layout.addLayout(grid)

        scan_group = QGroupBox("📎 Pièce d'identité")
        scan_group.setObjectName("sectionCard")
        scan_group_layout = QVBoxLayout(scan_group)
        scan_group_layout.setSpacing(8)
        scan_group_layout.setContentsMargins(16, 12, 16, 12)

        verso_layout = QHBoxLayout()
        self.check_verso = QCheckBox("Cette pièce possède un verso (CNI, Passeport)")
        self.check_verso.setChecked(True)
        self.check_verso.stateChanged.connect(self.on_verso_toggle)
        verso_layout.addWidget(self.check_verso)
        verso_layout.addStretch()
        scan_group_layout.addLayout(verso_layout)

        self.tab_widget = QTabWidget()
        self.tab_widget.setMinimumHeight(150)
        self.tab_widget.setMaximumHeight(170)

        recto_widget = QWidget()
        recto_layout = QVBoxLayout(recto_widget)
        recto_layout.setSpacing(4)
        recto_layout.setContentsMargins(6, 6, 6, 6)

        self.btn_scan_recto = QPushButton("📷  Importer le recto")
        self.btn_scan_recto.setObjectName("scanRectoBtn")
        self.btn_scan_recto.clicked.connect(lambda: self.scan_identity("recto"))
        recto_layout.addWidget(self.btn_scan_recto)

        self.recto_preview = QFrame()
        self.recto_preview.setObjectName("imagePreview")
        self.recto_preview.setFixedHeight(60)
        recto_layout.addWidget(self.recto_preview)

        self.tab_widget.addTab(recto_widget, "📄 Recto")

        verso_widget_tab = QWidget()
        verso_layout_tab = QVBoxLayout(verso_widget_tab)
        verso_layout_tab.setSpacing(4)
        verso_layout_tab.setContentsMargins(6, 6, 6, 6)

        self.btn_scan_verso = QPushButton("📷  Importer le verso")
        self.btn_scan_verso.setObjectName("scanVersoBtn")
        self.btn_scan_verso.clicked.connect(lambda: self.scan_identity("verso"))
        verso_layout_tab.addWidget(self.btn_scan_verso)

        self.verso_preview = QFrame()
        self.verso_preview.setObjectName("imagePreview")
        self.verso_preview.setFixedHeight(60)
        verso_layout_tab.addWidget(self.verso_preview)

        self.tab_widget.addTab(verso_widget_tab, "📄 Verso")
        self.tab_widget.setTabEnabled(1, True)

        scan_group_layout.addWidget(self.tab_widget)

        scan_info = QLabel("💡 Formats: PNG, JPG (max 5MB) - Les images sont sauvegardées dans data/photos/")
        scan_info.setStyleSheet("color: #94A3B8; font-size: 11px;")
        scan_group_layout.addWidget(scan_info)

        scroll_layout.addWidget(scan_group)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()

        self.btn_cancel = QPushButton("❌ Annuler")
        self.btn_cancel.setObjectName("cancelBtn")
        self.btn_cancel.setStyleSheet(
            "background-color: #F1F5F9; color: #475569; border: 1px solid #E5E7EB; border-radius: 10px; padding: 9px 16px; min-height: 40px; font-weight: 600;"
        )
        self.btn_cancel.clicked.connect(self.back_to_list.emit)

        self.btn_save = QPushButton("💾 Enregistrer")
        self.btn_save.setObjectName("saveBtn")
        self.btn_save.setStyleSheet(
            "background-color: #2563EB; color: white; border: none; border-radius: 10px; padding: 9px 16px; min-height: 40px; font-weight: 600;"
        )
        self.btn_save.clicked.connect(self.save_client)

        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        content_layout.addLayout(btn_layout)
        scroll_layout.addWidget(content_card)

        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)

    def on_type_piece_changed(self, type_piece: str):
        has_verso = type_piece in ["CNI", "Passeport"]

        self.check_verso.setChecked(has_verso)
        self.check_verso.setEnabled(has_verso)

        self.tab_widget.setTabEnabled(1, has_verso)

        if not has_verso:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷  Importer le verso")

    def on_verso_toggle(self, state: int):
        is_checked = state == Qt.CheckState.Checked
        self.tab_widget.setTabEnabled(1, is_checked)

        if not is_checked:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷  Importer le verso")

    def scan_identity(self, side: str):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"Sélectionner la pièce - {side}",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)"
        )

        if not file_path:
            return

        # Vérifier la taille du fichier (max 5MB)
        file_size = os.path.getsize(file_path)
        if file_size > 5 * 1024 * 1024:
            QMessageBox.warning(
                self,
                "⚠️ Fichier trop volumineux",
                "Le fichier dépasse 5MB. Veuillez choisir une image plus petite.",
                QMessageBox.StandardButton.Ok
            )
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
        if isinstance(side_or_widget, str):
            widget = self.recto_preview if side_or_widget == "recto" else self.verso_preview
        else:
            widget = side_or_widget

        if widget.layout():
            layout = widget.layout()
            while layout.count(): # type: ignore
                item = layout.takeAt(0) # type: ignore
                if item.widget(): # type: ignore
                    item.widget().deleteLater() # type: ignore

    def _save_image(self, source_path: str, client_id: int, side: str) -> Optional[str]:
        """Copie l'image dans le dossier data/photos/ et retourne le chemin"""
        if not source_path or not os.path.exists(source_path):
            return None

        # Déterminer l'extension
        ext = os.path.splitext(source_path)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.bmp']:
            ext = '.jpg'

        # Nom du fichier: client_{id}_{side}{ext}
        filename = f"client_{client_id}_{side}{ext}"
        dest_path = self.photos_dir / filename

        # Copier l'image
        shutil.copy2(source_path, dest_path)

        return str(dest_path)

    def _send_welcome_notifications(self, client_data: Dict[str, Any]):
        """Envoie les notifications de bienvenue par email et WhatsApp"""
        try:
            # Appeler la fonction de notification
            send_client_welcome(client_data)
            print(f"✅ Notifications envoyées pour {client_data.get('prenom')} {client_data.get('nom')}")
        except Exception as e:
            print(f"❌ Erreur lors de l'envoi des notifications: {e}")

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

        # Charger les images depuis le dossier data/photos/
        client_id = self.client_data.get('id')
        if client_id:
            # Chercher les images dans le dossier
            for file in self.photos_dir.glob(f"client_{client_id}_recto.*"):
                self.recto_saved_path = str(file)
                self.display_image_preview(str(file), self.recto_preview)
                self.btn_scan_recto.setText("🔄  Changer le recto")
                break

            for file in self.photos_dir.glob(f"client_{client_id}_verso.*"):
                self.verso_saved_path = str(file)
                self.display_image_preview(str(file), self.verso_preview)
                self.btn_scan_verso.setText("🔄  Changer le verso")
                self.check_verso.setChecked(True)
                self.tab_widget.setTabEnabled(1, True)
                break

    def save_client(self):
        nom = self.input_nom.text().strip()
        prenom = self.input_prenom.text().strip()
        email = self.input_email.text().strip()
        telephone = self.input_telephone.text().strip()
        profession = self.input_profession.text().strip()
        type_piece = self.combo_type_piece.currentText()
        numero_piece = self.input_numero_piece.text().strip()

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

        try:
            if self.is_edit_mode and self.client_data:
                client_id = self.client_data.get('id')

                if client_id is None:
                    raise ValueError("ID client introuvable")

                # Mettre à jour le client
                db.execute_query("""
                    UPDATE visiteurs SET
                        nom = %s, prenom = %s, email = %s, telephone = %s,
                        profession = %s,
                        type_piece = %s, numero_piece = %s
                    WHERE id = %s
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece, client_id))

                # Gérer les images
                if self.recto_image_path:
                    # Supprimer l'ancienne image si elle existe
                    if self.recto_saved_path and os.path.exists(self.recto_saved_path):
                        try:
                            os.remove(self.recto_saved_path)
                        except:
                            pass
                    # Sauvegarder la nouvelle image
                    self._save_image(self.recto_image_path, client_id, "recto")

                if self.check_verso.isChecked() and self.verso_image_path:
                    # Supprimer l'ancienne image si elle existe
                    if self.verso_saved_path and os.path.exists(self.verso_saved_path):
                        try:
                            os.remove(self.verso_saved_path)
                        except:
                            pass
                    # Sauvegarder la nouvelle image
                    self._save_image(self.verso_image_path, client_id, "verso")

                QMessageBox.information(self, "✅ Succès", "Client modifié avec succès !", QMessageBox.StandardButton.Ok)

            else:
                # Créer le client
                user_id = auth.current_user.id if auth.current_user else None
                client_id = db.insert_and_get_id("""
                    INSERT INTO visiteurs (
                        nom, prenom, email, telephone, profession,
                        type_piece, numero_piece,
                        secretaire_id, date_arrivee
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece,
                      user_id, datetime.now()))

                if client_id is None:
                    raise ValueError("Erreur lors de la création du client")

                # Sauvegarder les images avec l'ID du client
                if self.recto_image_path:
                    self._save_image(self.recto_image_path, client_id, "recto")

                if self.check_verso.isChecked() and self.verso_image_path:
                    self._save_image(self.verso_image_path, client_id, "verso")

                # ===== ENVOI DES NOTIFICATIONS DE BIENVENUE =====
                client_data = {
                    'id': client_id,
                    'nom': nom,
                    'prenom': prenom,
                    'email': email,
                    'telephone': telephone,
                    'profession': profession
                }
                self._send_welcome_notifications(client_data)

                QMessageBox.information(self, "✅ Succès", f"Client {prenom} {nom} enregistré !\n\n📧 Un email de bienvenue a été envoyé.\n📱 Un message WhatsApp a également été envoyé.", QMessageBox.StandardButton.Ok)

            self.client_saved.emit()
            self.back_to_list.emit()

        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
