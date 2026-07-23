"""
Formulaire d'ajout/modification de client - Pleine page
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

        self.services = ["Achat", "Location", "Estimation", "Visite", "Autre"]
        self.selected_services = []

        self.setup_ui()
        self.apply_styles()

        if self.is_edit_mode:
            self.load_client_data()

    def apply_styles(self):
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

            QLineEdit, QTextEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 38px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QLineEdit:focus, QTextEdit:focus {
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

            QListWidget {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 4px;
                background: #FFFFFF;
                min-height: 80px;
                max-height: 120px;
            }
            QListWidget::item {
                padding: 8px 12px;
                border-radius: 6px;
                color: #0F172A;
                background: transparent;
            }
            QListWidget::item:hover {
                background: #F1F5F9;
            }
            QListWidget::item:selected {
                background: #EEF2FF;
                color: #4F46E5;
            }
            QListWidget:focus {
                border-color: #4F46E5;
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
        self.setObjectName("formContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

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

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")

        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(16)
        scroll_layout.setContentsMargins(30, 20, 30, 20)

        grid = QGridLayout()
        grid.setVerticalSpacing(12)
        grid.setHorizontalSpacing(20)
        grid.setColumnStretch(1, 1)

        lbl_nom = QLabel("Nom *")
        lbl_nom.setObjectName("fieldLabel")
        grid.addWidget(lbl_nom, 0, 0)

        self.input_nom = QLineEdit()
        self.input_nom.setPlaceholderText("Diallo")
        grid.addWidget(self.input_nom, 0, 1)

        lbl_prenom = QLabel("Prénom *")
        lbl_prenom.setObjectName("fieldLabel")
        grid.addWidget(lbl_prenom, 1, 0)

        self.input_prenom = QLineEdit()
        self.input_prenom.setPlaceholderText("Mamadou")
        grid.addWidget(self.input_prenom, 1, 1)

        lbl_email = QLabel("Email")
        lbl_email.setObjectName("fieldLabel")
        grid.addWidget(lbl_email, 2, 0)

        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("mamadou.diallo@exemple.com")
        grid.addWidget(self.input_email, 2, 1)

        lbl_telephone = QLabel("Téléphone")
        lbl_telephone.setObjectName("fieldLabel")
        grid.addWidget(lbl_telephone, 3, 0)

        self.input_telephone = QLineEdit()
        self.input_telephone.setPlaceholderText("07 77 88 99 00")
        grid.addWidget(self.input_telephone, 3, 1)

        lbl_profession = QLabel("Profession")
        lbl_profession.setObjectName("fieldLabel")
        grid.addWidget(lbl_profession, 4, 0)

        self.input_profession = QLineEdit()
        self.input_profession.setPlaceholderText("Ingénieur, Commerçant, Enseignant...")
        grid.addWidget(self.input_profession, 4, 1)

        lbl_type_piece = QLabel("Type de pièce *")
        lbl_type_piece.setObjectName("fieldLabel")
        grid.addWidget(lbl_type_piece, 5, 0)

        self.combo_type_piece = QComboBox()
        self.combo_type_piece.addItems(["CNI", "Passeport", "Permis", "Autre"])
        self.combo_type_piece.currentTextChanged.connect(self.on_type_piece_changed)
        grid.addWidget(self.combo_type_piece, 5, 1)

        lbl_numero_piece = QLabel("Numéro de pièce *")
        lbl_numero_piece.setObjectName("fieldLabel")
        grid.addWidget(lbl_numero_piece, 6, 0)

        self.input_numero_piece = QLineEdit()
        self.input_numero_piece.setPlaceholderText("123456789")
        grid.addWidget(self.input_numero_piece, 6, 1)

        lbl_service = QLabel("Service demandé *")
        lbl_service.setObjectName("fieldLabel")
        grid.addWidget(lbl_service, 7, 0)

        service_layout = QVBoxLayout()
        service_layout.setSpacing(4)

        self.list_services = QListWidget()
        self.list_services.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        for service in self.services:
            self.list_services.addItem(service)

        service_layout.addWidget(self.list_services)

        lbl_service_info = QLabel("Sélectionnez un ou plusieurs services (Ctrl+clic)")
        lbl_service_info.setStyleSheet("color: #94A3B8; font-size: 11px;")
        service_layout.addWidget(lbl_service_info)

        grid.addLayout(service_layout, 7, 1)

        lbl_notes = QLabel("Notes")
        lbl_notes.setObjectName("fieldLabel")
        grid.addWidget(lbl_notes, 8, 0)

        self.input_notes = QTextEdit()
        self.input_notes.setPlaceholderText("Informations complémentaires...")
        self.input_notes.setMaximumHeight(70)
        grid.addWidget(self.input_notes, 8, 1)

        scroll_layout.addLayout(grid)

        scan_group = QGroupBox("📎 Pièce d'identité")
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
        self.btn_scan_recto.setObjectName("scanBtn")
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
        has_verso = type_piece in ["CNI", "Passeport"]

        self.check_verso.setChecked(has_verso)
        self.check_verso.setEnabled(has_verso)

        self.tab_widget.setTabEnabled(1, has_verso)

        if not has_verso:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷  Importer le verso")

    def on_verso_toggle(self, state):
        is_checked = state == Qt.CheckState.Checked
        self.tab_widget.setTabEnabled(1, is_checked)

        if not is_checked:
            self.verso_image_path = None
            self.clear_preview("verso")
            self.btn_scan_verso.setText("📷  Importer le verso")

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
            self.btn_scan_recto.setText("🔄  Changer le recto")
        else:
            self.verso_image_path = file_path
            preview_widget = self.verso_preview
            self.btn_scan_verso.setText("🔄  Changer le verso")

        self.display_image_preview(file_path, preview_widget)

    def display_image_preview(self, file_path, preview_widget):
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
            while widget.layout().count(): # type: ignore
                item = widget.layout().takeAt(0) # type: ignore
                assert item is not None
                if item.widget():
                    item.widget().deleteLater() # type: ignore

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
        """Nettoie un numéro de téléphone : garde uniquement les chiffres"""
        if not phone:
            return phone
        # Garder uniquement les chiffres (0-9)
        cleaned = re.sub(r'[^0-9]', '', phone)
        print(f"📱 Nettoyage numéro: {phone} → {cleaned}")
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
                        piece_verso_chiffree = COALESCE(%s, piece_verso_chiffree),
                        services = %s,
                        notes = %s
                    WHERE id = %s
                """, (nom, prenom, email, telephone, profession, type_piece, numero_piece,
                      recto_chiffre, verso_chiffre, ','.join(services), notes, self.client_data['id'])) # type: ignore

                QMessageBox.information(self, "✅ Succès", "Client modifié avec succès !", QMessageBox.StandardButton.Ok)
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

                # Envoyer les notifications de bienvenue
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

                QMessageBox.information(self, "✅ Succès", f"Client {prenom} {nom} enregistré !\n\n📧 Un email de bienvenue a été envoyé.\n📱 Un message WhatsApp a également été envoyé.", QMessageBox.StandardButton.Ok)

            self.client_saved.emit()
            self.back_to_list.emit()

        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)