"""
Page Demandes - Gestion des demandes
SIGB-CI Gestion des Clients - Style harmonisé
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QMessageBox,
    QComboBox, QLabel, QDialog, QTextEdit,
    QFileDialog, QFrame, QScrollArea, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QColor
from datetime import datetime
from pathlib import Path

try:
    import qtawesome as qta
    HAS_QT_AWESOME = True
except ImportError:
    HAS_QT_AWESOME = False

from ...database.connexion import db
from ..widgets.demande_form import DemandeForm
from ...utils.exporter import exporter
from ...utils.message_box import MessageBox
from ..style import get_app_theme, get_demande_status_map


class DemandesPage(QWidget):
    """Page Demandes - Style SIGB-CI"""
    
    # Couleurs harmonisées avec le thème global SIGB-CI
    COLORS = get_app_theme()
    COLORS.update({
        'card_bg': '#FFFFFF',
        'shadow': 'rgba(15, 23, 42, 0.08)',
    })
    
    demande_saved = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.demande_form = None
        self.demande_stack = None
        self.demande_form_container = None
        
        self.photos_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'photos'
        self._data_loaded = False
        
        self.setup_ui()
        self.apply_styles()
    
    def apply_styles(self):
        """Applique les styles CSS - Style SIGB-CI"""
        self.setStyleSheet(f"""
            QWidget#demandesContainer {{
                background: transparent;
            }}
            
            /* En-tête */
            QFrame#header {{
                background: {self.COLORS['white']};
                border-bottom: 1px solid {self.COLORS['border']};
                padding: 16px 32px;
            }}
            
            QLabel#sectionTitle {{
                font-size: 24px;
                font-weight: 700;
                color: {self.COLORS['text']};
                background: transparent;
                letter-spacing: -0.3px;
            }}
            QLabel#sectionSubtitle {{
                font-size: 14px;
                font-weight: 400;
                color: {self.COLORS['text_secondary']};
                background: transparent;
            }}
            
            /* Bouton Nouvelle demande */
            QPushButton#actionBtn {{
                background: {self.COLORS['primary']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 22px;
                font-weight: 600;
                font-size: 14px;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#actionBtn:hover {{
                background: {self.COLORS['primary_light']};
            }}
            QPushButton#actionBtn:pressed {{
                background: {self.COLORS['primary_dark']};
            }}
            
            /* Bouton Export Excel */
            QPushButton#exportBtn {{
                background: #111827;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 20px;
                font-weight: 600;
                font-size: 13px;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#exportBtn:hover {{
                background: #1F2937;
            }}
            QPushButton#exportBtn:pressed {{
                background: #030712;
            }}
            
            /* ComboBox */
            QComboBox {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 8px 14px;
                font-size: 13px;
                min-height: 40px;
                background: {self.COLORS['white']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QComboBox:hover {{
                border-color: {self.COLORS['primary_light']};
            }}
            QComboBox:focus {{
                border-color: {self.COLORS['primary']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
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
                border-radius: 6px;
                color: {self.COLORS['text']};
            }}
            QComboBox QAbstractItemView::item:hover {{
                background: #F1F5F9;
            }}
            QComboBox QAbstractItemView::item:selected {{
                background: #EEF2FF;
                color: {self.COLORS['primary']};
            }}
            
            /* Tableau */
            QTableWidget {{
                background: {self.COLORS['white']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 12px;
                gridline-color: #F1F5F9;
            }}
            QTableWidget::item {{
                padding: 12px 16px;
                border: none;
                color: {self.COLORS['text']};
                background: transparent;
            }}
            QTableWidget::item:selected {{
                background: #EEF2FF;
                color: {self.COLORS['text']};
            }}
            QHeaderView::section {{
                background: #F8FAFC;
                padding: 12px 16px;
                border: none;
                border-bottom: 2px solid {self.COLORS['border']};
                font-weight: 600;
                color: {self.COLORS['text_secondary']};
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
                text-align: center;
            }}
            QHeaderView::section:first {{
                border-radius: 12px 0 0 0;
            }}
            QHeaderView::section:last {{
                border-radius: 0 12px 0 0;
            }}
            
            /* Boutons d'action dans le tableau */
            QPushButton#statusBtn,
            QPushButton#editBtn,
            QPushButton#deleteBtn {{
                background: {self.COLORS['white']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 6px;
                padding: 0px;
                min-width: 24px;
                min-height: 24px;
            }}
            QPushButton#statusBtn:hover {{
                background: {self.COLORS['primary_light']};
                border-color: {self.COLORS['primary']};
            }}
            QPushButton#editBtn:hover {{
                background: {self.COLORS['primary_light']};
                border-color: {self.COLORS['warning']};
            }}
            QPushButton#deleteBtn:hover {{
                background: #FEF2F2;
                border-color: {self.COLORS['danger']};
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
            
            /* Form Container */
            QFrame#formContainer {{
                background: {self.COLORS['bg']};
                border-radius: 16px;
                padding: 8px;
            }}
        """)
    
    def setup_ui(self):
        self.setObjectName("demandesContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === CONTENU ===
        self.demande_stack = QStackedWidget()
        
        # Liste des demandes
        list_widget = QWidget()
        list_widget.setStyleSheet("background: transparent;")
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(32, 20, 32, 32)
        list_layout.setSpacing(16)
        
        # Barre d'actions
        actions = QHBoxLayout()
        actions.setSpacing(12)
        
        btn_new = QPushButton("➕ Nouvelle demande")
        btn_new.setObjectName("actionBtn")
        btn_new.setStyleSheet("""
            QPushButton#actionBtn {
                background: #2563EB;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 14px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton#actionBtn:hover {
                background: #3B82F6;
            }
            QPushButton#actionBtn:pressed {
                background: #1D4ED8;
            }
        """)
        btn_new.clicked.connect(self.show_add_demande_form)
        actions.addWidget(btn_new)
        
        actions.addStretch()
        
        lbl_filter = QLabel("Filtrer:")
        lbl_filter.setStyleSheet(f"font-weight: 600; color: {self.COLORS['text']}; background: transparent;")
        actions.addWidget(lbl_filter)
        
        self.combo_filter = QComboBox()
        self.combo_filter.addItems(["Tous", "En attente", "En cours", "Traité", "Annulé"])
        self.combo_filter.currentTextChanged.connect(self.load_demandes)
        actions.addWidget(self.combo_filter)
        
        btn_export_excel = QPushButton("📊 Excel")
        btn_export_excel.setObjectName("exportBtn")
        btn_export_excel.setStyleSheet("""
            QPushButton#exportBtn {
                background: #111827;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 14px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton#exportBtn:hover {
                background: #1F2937;
            }
            QPushButton#exportBtn:pressed {
                background: #030712;
            }
        """)
        btn_export_excel.clicked.connect(self.export_excel)
        actions.addWidget(btn_export_excel)
        
        list_layout.addLayout(actions)
        
        # Tableau
        self.demandes_table = QTableWidget()
        self.demandes_table.setColumnCount(5)
        self.demandes_table.setHorizontalHeaderLabels(["Client", "Type", "Statut", "Date", "Actions"])
        header = self.demandes_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.demandes_table.setColumnWidth(4, 122)
        self.demandes_table.setShowGrid(False)
        self.demandes_table.verticalHeader().setVisible(False)
        self.demandes_table.verticalHeader().setDefaultSectionSize(56)
        self.demandes_table.setAlternatingRowColors(False)
        self.demandes_table.setMinimumHeight(300)
        self.demandes_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        
        list_layout.addWidget(self.demandes_table)
        
        # Formulaire
        self.demande_form_container = QFrame()
        self.demande_form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(self.demande_form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(0)
        self.demande_form_container.hide()
        
        self.demande_stack.addWidget(list_widget)
        self.demande_stack.addWidget(self.demande_form_container)
        
        main_layout.addWidget(self.demande_stack)
    
    def load_demandes(self):
        try:
            self.demandes_table.setColumnWidth(4, 122)

            filter_text = self.combo_filter.currentText() if hasattr(self, 'combo_filter') else "Tous"
            
            query = """
                SELECT d.id, d.type_demande, d.statut, d.date_creation,
                       v.nom as client_nom, v.prenom as client_prenom
                FROM demandes d
                JOIN visiteurs v ON d.visiteur_id = v.id
            """
            
            conditions = []
            params = []
            
            if filter_text == "En attente":
                conditions.append("d.statut = 'en_attente'")
            elif filter_text == "En cours":
                conditions.append("d.statut = 'en_cours'")
            elif filter_text == "Traité":
                conditions.append("d.statut = 'traite'")
            elif filter_text == "Annulé":
                conditions.append("d.statut = 'annule'")
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            query += " ORDER BY d.date_creation DESC LIMIT 100"
            
            demandes = db.execute_query(query, tuple(params) if params else None)
            
            statut_map = get_demande_status_map(self.COLORS)
            
            self.demandes_table.setRowCount(len(demandes) if demandes else 0)
            if demandes:
                for row, d in enumerate(demandes):
                    # Client
                    client_item = QTableWidgetItem(f"{d['client_prenom']} {d['client_nom']}")
                    client_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.demandes_table.setItem(row, 0, client_item)
                    
                    # Type
                    type_item = QTableWidgetItem(d['type_demande'])
                    type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.demandes_table.setItem(row, 1, type_item)
                    
                    # Statut
                    statut_meta = statut_map.get(d['statut'], {
                        'color': self.COLORS['text_secondary'],
                        'label_with_icon': d['statut'],
                    })
                    statut_item = QTableWidgetItem(statut_meta['label_with_icon']) # type: ignore
                    statut_item.setForeground(QColor(statut_meta['color']))
                    statut_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.demandes_table.setItem(row, 2, statut_item)
                    
                    # Date
                    date_item = QTableWidgetItem(
                        d['date_creation'].strftime("%d/%m/%Y") if d['date_creation'] else ""
                    )
                    date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.demandes_table.setItem(row, 3, date_item)
                    
                    # Actions
                    action_widget = QWidget()
                    action_widget.setFixedSize(78, 24)
                    action_layout = QHBoxLayout(action_widget)
                    action_layout.setContentsMargins(0, 0, 0, 0)
                    action_layout.setSpacing(3)
                    action_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    btn_status = QPushButton()
                    btn_status.setFixedSize(24, 24)
                    btn_status.setCursor(Qt.PointingHandCursor)
                    btn_status.setToolTip("Changer le statut")
                    btn_status.setObjectName("statusBtn")
                    if HAS_QT_AWESOME:
                        btn_status.setIcon(qta.icon('fa5s.flag', color=self.COLORS['primary']))
                        btn_status.setIconSize(QSize(12, 12))
                    else:
                        btn_status.setText("📌")
                    btn_status.clicked.connect(lambda checked, d=d: self.change_statut(d))
                    action_layout.addWidget(btn_status)
                    
                    btn_edit = QPushButton()
                    btn_edit.setFixedSize(24, 24)
                    btn_edit.setCursor(Qt.PointingHandCursor)
                    btn_edit.setToolTip("Modifier")
                    btn_edit.setObjectName("editBtn")
                    if HAS_QT_AWESOME:
                        btn_edit.setIcon(qta.icon('fa5s.pen', color=self.COLORS['warning']))
                        btn_edit.setIconSize(QSize(12, 12))
                    else:
                        btn_edit.setText("✏️")
                    btn_edit.clicked.connect(lambda checked, d=d: self.show_edit_demande_form(d))
                    action_layout.addWidget(btn_edit)
                    
                    btn_delete = QPushButton()
                    btn_delete.setFixedSize(24, 24)
                    btn_delete.setCursor(Qt.PointingHandCursor)
                    btn_delete.setToolTip("Supprimer")
                    btn_delete.setObjectName("deleteBtn")
                    if HAS_QT_AWESOME:
                        btn_delete.setIcon(qta.icon('fa5s.trash-alt', color=self.COLORS['danger']))
                        btn_delete.setIconSize(QSize(12, 12))
                    else:
                        btn_delete.setText("🗑️")
                    btn_delete.clicked.connect(lambda checked, d=d: self.delete_demande(d))
                    action_layout.addWidget(btn_delete)
                    
                    self.demandes_table.setCellWidget(row, 4, action_widget)
                    
                    # Hauteur des lignes
                    self.demandes_table.setRowHeight(row, 56)
                    
        except Exception as e:
            print(f"Erreur chargement demandes: {e}")
    
    def show_add_demande_form(self, client_id=None):
        self.show_demande_form(client_id=client_id)
    
    def show_edit_demande_form(self, demande_data):
        self.show_demande_form(demande_data=demande_data)
    
    def show_demande_form(self, demande_data=None, client_id=None):
        if not self.demande_form_container:
            return
        
        if hasattr(self, 'demande_form') and self.demande_form:
            if self.demande_form_container.layout():
                self.demande_form_container.layout().removeWidget(self.demande_form) # type: ignore
            self.demande_form.deleteLater()
            self.demande_form = None
        
        self.demande_form = DemandeForm(self, demande_data, client_id)
        self.demande_form.back_to_list.connect(self.hide_demande_form)
        self.demande_form.demande_saved.connect(self.on_demande_saved)
        
        if self.demande_form_container.layout():
            self.demande_form_container.layout().addWidget(self.demande_form) # type: ignore
        
        self.demande_form_container.show()
        assert self.demande_stack is not None
        self.demande_stack.setCurrentWidget(self.demande_form_container)
    
    def hide_demande_form(self):
        if self.demande_form_container:
            self.demande_form_container.hide()
        
        if self.demande_stack:
            self.demande_stack.setCurrentIndex(0)
        
        self.load_demandes()
    
    def on_demande_saved(self):
        self.load_demandes()
        if self.parent_window:
            self.parent_window.load_dashboard()
    
    def change_statut(self, demande):
        dialog = QDialog(self)
        dialog.setWindowTitle("📌 Changer le statut")
        dialog.setMinimumSize(450, 280)
        dialog.setModal(True)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: {self.COLORS['white']};
                border-radius: 16px;
            }}
            QLabel {{
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QTextEdit {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 14px;
                background: {self.COLORS['white']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QTextEdit:focus {{
                border-color: {self.COLORS['primary']};
            }}
            QPushButton#cancelBtn {{
                background: #F1F5F9;
                color: {self.COLORS['text_secondary']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 10px 24px;
                font-weight: 500;
                font-size: 14px;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#cancelBtn:hover {{
                background: #E5E7EB;
            }}
            QPushButton#saveBtn {{
                background: {self.COLORS['primary']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 24px;
                font-weight: 600;
                font-size: 14px;
                min-height: 40px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#saveBtn:hover {{
                background: {self.COLORS['primary_light']};
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        
        current_status = demande['statut']
        status_labels = {
            'en_attente': '⏳ En attente',
            'en_cours': '🔄 En cours',
            'traite': '✅ Traité',
            'annule': '❌ Annulé',
        }
        
        lbl_current = QLabel(f"Statut actuel: {status_labels.get(current_status, current_status)}")
        lbl_current.setStyleSheet(f"font-weight: 600; color: {self.COLORS['text']};")
        layout.addWidget(lbl_current)
        
        lbl_new = QLabel("Nouveau statut:")
        lbl_new.setStyleSheet(f"font-weight: 500; color: {self.COLORS['text']};")
        layout.addWidget(lbl_new)
        
        combo_status = QComboBox()
        combo_status.setStyleSheet(f"""
            QComboBox {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 14px;
                min-height: 40px;
                background: {self.COLORS['white']};
                color: {self.COLORS['text']};
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QComboBox:focus {{
                border-color: {self.COLORS['primary']};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {self.COLORS['text_secondary']};
                margin-right: 10px;
            }}
        """)
        status_items = [
            ('en_attente', '⏳ En attente'),
            ('en_cours', '🔄 En cours'),
            ('traite', '✅ Traité'),
            ('annule', '❌ Annulé')
        ]
        
        current_index = 0
        for i, (value, label) in enumerate(status_items):
            combo_status.addItem(label, value)
            if value == current_status:
                current_index = i
        
        combo_status.setCurrentIndex(current_index)
        layout.addWidget(combo_status)
        
        lbl_comment = QLabel("Commentaire (optionnel):")
        lbl_comment.setStyleSheet(f"font-weight: 500; color: {self.COLORS['text']};")
        layout.addWidget(lbl_comment)
        
        input_comment = QTextEdit()
        input_comment.setPlaceholderText("Ajoutez un commentaire sur ce changement...")
        input_comment.setMaximumHeight(60)
        layout.addWidget(input_comment)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()
        
        btn_cancel = QPushButton("Annuler")
        btn_cancel.setObjectName("cancelBtn")
        btn_cancel.clicked.connect(dialog.reject)
        
        btn_save = QPushButton("✅ Valider")
        btn_save.setObjectName("saveBtn")
        btn_save.clicked.connect(lambda: self._update_status(dialog, demande, combo_status, input_comment))
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)
        
        dialog.exec()
    
    def _update_status(self, dialog, demande, combo_status, input_comment):
        new_status = combo_status.currentData()
        comment = input_comment.toPlainText().strip()
        
        try:
            db.execute_query("""
                UPDATE demandes SET statut = %s, commentaires = CONCAT(commentaires, %s)
                WHERE id = %s
            """, (new_status, f"\n[{datetime.now().strftime('%d/%m/%Y %H:%M')}] Changement statut -> {new_status}: {comment}", demande['id']))
            
            MessageBox.information(dialog, "✅ Succès", "Statut mis à jour !")
            dialog.accept()
            self.load_demandes()
            if self.parent_window:
                self.parent_window.load_dashboard()
            
        except Exception as e:
            MessageBox.critical(dialog, "❌ Erreur", f"Erreur: {str(e)}")
    
    def delete_demande(self, demande):
        reply = MessageBox.question(
            self,
            "🗑️ Supprimer la demande",
            f"Êtes-vous sûr de vouloir supprimer cette demande ?\n⚠️ Action irréversible."
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                db.execute_query("DELETE FROM demandes WHERE id = %s", (demande['id'],))
                MessageBox.information(self, "✅ Succès", "Demande supprimée.")
                self.load_demandes()
                if self.parent_window:
                    self.parent_window.load_dashboard()
            except Exception as e:
                MessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}")
    
    def get_piece_files(self, client_id):
        piece_files = []
        if client_id:
            for file in self.photos_dir.glob(f"client_{client_id}_recto.*"):
                piece_files.append(file.name)
            for file in self.photos_dir.glob(f"client_{client_id}_verso.*"):
                piece_files.append(file.name)
        return ', '.join(piece_files) if piece_files else 'Aucune'
    
    def get_demandes_data(self):
        """Récupère les données pour l'export Excel en respectant le filtre actif."""
        try:
            filter_text = self.combo_filter.currentText() if hasattr(self, 'combo_filter') else "Tous"
            
            query = """
                SELECT 
                    d.visiteur_id,
                    v.nom as client_nom, 
                    v.prenom as client_prenom,
                    v.email as client_email,
                    v.telephone as client_telephone,
                    v.profession as client_profession,
                    d.type_demande,
                    d.description,
                    d.statut,
                    d.date_creation
                FROM demandes d
                JOIN visiteurs v ON d.visiteur_id = v.id
            """
            
            conditions = []
            params = []
            
            if filter_text == "En attente":
                conditions.append("d.statut = 'en_attente'")
            elif filter_text == "En cours":
                conditions.append("d.statut = 'en_cours'")
            elif filter_text == "Traité":
                conditions.append("d.statut = 'traite'")
            elif filter_text == "Annulé":
                conditions.append("d.statut = 'annule'")
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            query += " ORDER BY d.date_creation DESC LIMIT 1000"
            
            demandes = db.execute_query(query, tuple(params) if params else None)
            
            if not demandes:
                return []
            
            statut_labels = {
                'en_attente': 'En attente',
                'en_cours': 'En cours',
                'traite': 'Traité',
                'annule': 'Annulé'
            }
            
            result = []
            for d in demandes:
                piece_files = self.get_piece_files(d['visiteur_id'])
                
                result.append({
                    'Client': f"{d['client_prenom']} {d['client_nom']}",
                    'Email': d['client_email'] or '',
                    'Téléphone': d['client_telephone'] or '',
                    'Profession': d['client_profession'] or '',
                    "Pièce d'identité": piece_files,
                    'Type de demande': d['type_demande'],
                    'Description': d.get('description', ''),
                    'Statut': statut_labels.get(d['statut'], d['statut']),
                    'Date': d['date_creation'].strftime("%d/%m/%Y %H:%M") if d['date_creation'] else ''
                })
            
            return result
            
        except Exception as e:
            print(f"Erreur récupération données: {e}")
            return []
    
    def export_excel(self):
        try:
            data = self.get_demandes_data()
            
            if not data:
                MessageBox.warning(
                    self,
                    "⚠️ Aucune donnée",
                    "Aucune demande à exporter."
                )
                return
            
            filter_text = self.combo_filter.currentText() if hasattr(self, 'combo_filter') else "Tous"
            if filter_text == "Tous":
                titre = "Liste complète des demandes"
            else:
                titre = f"Liste des demandes - Statut: {filter_text}"
            
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Sauvegarder le fichier Excel",
                f"demandes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                "Fichiers Excel (*.xlsx)"
            )
            
            if not filename:
                return
            
            exporter.export_demandes_to_excel(data, filename, titre)
            
            MessageBox.information(
                self,
                "✅ Export réussi",
                f"Le fichier Excel a été exporté :\n{filename}"
            )
            
        except Exception as e:
            MessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de l'export Excel :\n{str(e)}"
            )