"""
Page Clients - Gestion des clients
SIGB-CI - Design professionnel avec icônes
"""
import sys
import os
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QMessageBox,
    QDialog, QLabel, QFrame, QScrollArea,
    QAbstractItemView
)
from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QPixmap, QColor, QIcon

# Ajout du chemin du projet
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

from src.database.connexion import db
from src.gui.widgets.client_form import ClientForm
from src.utils.message_box import MessageBox  # ✅ Import de MessageBox
from src.gui.style import get_app_theme

# Icônes professionnelles
try:
    import qtawesome as qta
    HAS_QT_AWESOME = True
except ImportError:
    HAS_QT_AWESOME = False
    print("[WARN] qtawesome non installe. Installez avec: pip install qtawesome")


class ClientsPage(QWidget):
    """Page Gestion des clients - Style SIGB-CI"""
    
    # Couleurs harmonisées avec le thème global SIGB-CI
    COLORS = get_app_theme()
    COLORS.update({
        'card_bg': '#FFFFFF',
        'shadow': 'rgba(15, 23, 42, 0.08)',
    })
    
    client_saved = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.client_form = None
        self.client_stack = None
        self.client_form_container = None
        
        self.photos_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'photos'
        self._data_loaded = False
        
        self.setup_ui()
    
    def apply_styles(self):
        """Applique les styles CSS - Style SIGB-CI"""
        self.setStyleSheet(f"""
            QWidget#clientsContainer {{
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
            
            /* Bouton Nouveau client */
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
            
            QLabel#countLabel {{
                color: {self.COLORS['text_secondary']};
                font-size: 14px;
                font-weight: 500;
                padding: 4px 12px;
                background: {self.COLORS['bg']};
                border-radius: 8px;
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
            QPushButton#viewBtn,
            QPushButton#editBtn,
            QPushButton#deleteBtn {{
                background: {self.COLORS['white']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 6px;
                padding: 0px;
                min-width: 24px;
                min-height: 24px;
            }}
            QPushButton#viewBtn:hover {{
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
            
            /* Form Container */
            QFrame#formContainer {{
                background: {self.COLORS['bg']};
                border-radius: 16px;
                padding: 8px;
            }}
        """)

    def setup_ui(self):
        self.setObjectName("clientsContainer")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.client_stack = QStackedWidget()
        
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 0, 0, 0)
        list_layout.setSpacing(0)
        
        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(32, 20, 32, 32)
        content_layout.setSpacing(16)
        
        actions = QHBoxLayout()
        actions.setSpacing(12)
        actions.setContentsMargins(0, 0, 0, 0)
        
        btn_new = QPushButton("➕ Nouveau client")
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
        btn_new.clicked.connect(self.show_add_client_form)
        actions.addWidget(btn_new)
        
        actions.addStretch()
        
        self.count_label = QLabel("0 visiteurs")
        self.count_label.setObjectName("countLabel")
        self.count_label.setStyleSheet("color: #6B7280; font-size: 13px; font-weight: 600; background: transparent;")
        actions.addWidget(self.count_label)
        
        content_layout.addLayout(actions)
        
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(7)
        self.clients_table.setHorizontalHeaderLabels(["Nom", "Prénom", "Email", "Téléphone", "Profession", "Date", "Actions"])
        self.clients_table.verticalHeader().setDefaultSectionSize(56)
        self.clients_table.verticalHeader().setVisible(False)
        header = self.clients_table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.clients_table.setColumnWidth(6, 130)
        self.clients_table.setShowGrid(False)
        self.clients_table.setMinimumHeight(320)
        self.clients_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.clients_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.clients_table.setAlternatingRowColors(False)
        
        content_layout.addWidget(self.clients_table)
        
        list_layout.addWidget(content_widget)
        
        self.client_form_container = QFrame()
        self.client_form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(self.client_form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(0)
        self.client_form_container.hide()
        
        self.client_stack.addWidget(list_widget)
        self.client_stack.addWidget(self.client_form_container)
        
        layout.addWidget(self.client_stack)
        
        self.apply_styles()
    
    def load_clients(self):
        try:
            self.clients_table.setColumnWidth(6, 130)

            clients = db.execute_query("""
                SELECT id, nom, prenom, email, telephone, profession, date_arrivee
                FROM visiteurs
                ORDER BY date_arrivee DESC
                LIMIT 50
            """)
            
            count = len(clients) if clients else 0
            self.count_label.setText(f"{count} visiteurs")
            self.clients_table.setRowCount(count)
            
            for row in range(count):
                self.clients_table.setRowHeight(row, 56)
            
            if clients:
                for row, c in enumerate(clients):
                    self.clients_table.setItem(row, 0, QTableWidgetItem(str(c['nom']) if c['nom'] else ''))
                    self.clients_table.setItem(row, 1, QTableWidgetItem(str(c['prenom']) if c['prenom'] else ''))
                    self.clients_table.setItem(row, 2, QTableWidgetItem(str(c['email']) if c['email'] else '-'))
                    self.clients_table.setItem(row, 3, QTableWidgetItem(str(c['telephone']) if c['telephone'] else '-'))
                    self.clients_table.setItem(row, 4, QTableWidgetItem(str(c['profession']) if c['profession'] else '-'))
                    
                    date_str = c['date_arrivee'].strftime("%d/%m/%Y") if c['date_arrivee'] else ""
                    self.clients_table.setItem(row, 5, QTableWidgetItem(date_str))
                    
                    # === BOUTONS D'ACTION AVEC FOND BLANC ===
                    action_widget = QWidget()
                    action_widget.setFixedSize(78, 24)
                    action_layout = QHBoxLayout(action_widget)
                    action_layout.setContentsMargins(0, 0, 0, 0)
                    action_layout.setSpacing(3)
                    action_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    # Bouton Voir
                    btn_view = QPushButton()
                    btn_view.setFixedSize(24, 24)
                    btn_view.setCursor(Qt.PointingHandCursor) # type: ignore
                    btn_view.setToolTip("Voir les détails")
                    btn_view.setObjectName("viewBtn")
                    if HAS_QT_AWESOME:
                        icon = qta.icon('fa5s.eye', color=self.COLORS['primary']) # type: ignore
                        btn_view.setIcon(icon)
                        btn_view.setIconSize(QSize(12, 12))
                    else:
                        btn_view.setText("👁")
                    btn_view.clicked.connect(lambda checked, client_id=c['id']: self.view_client(client_id))
                    action_layout.addWidget(btn_view)
                    
                    # Bouton Modifier
                    btn_edit = QPushButton()
                    btn_edit.setFixedSize(24, 24)
                    btn_edit.setCursor(Qt.PointingHandCursor) # type: ignore
                    btn_edit.setToolTip("Modifier")
                    btn_edit.setObjectName("editBtn")
                    if HAS_QT_AWESOME:
                        icon = qta.icon('fa5s.pen', color=self.COLORS['warning']) # type: ignore
                        btn_edit.setIcon(icon)
                        btn_edit.setIconSize(QSize(12, 12))
                    else:
                        btn_edit.setText("✏️")
                    btn_edit.clicked.connect(lambda checked, client_id=c['id']: self.edit_client(client_id))
                    action_layout.addWidget(btn_edit)
                    
                    # Bouton Supprimer
                    btn_delete = QPushButton()
                    btn_delete.setFixedSize(24, 24)
                    btn_delete.setCursor(Qt.PointingHandCursor) # type: ignore
                    btn_delete.setToolTip("Supprimer")
                    btn_delete.setObjectName("deleteBtn")
                    if HAS_QT_AWESOME:
                        icon = qta.icon('fa5s.trash-alt', color=self.COLORS['danger']) # type: ignore
                        btn_delete.setIcon(icon)
                        btn_delete.setIconSize(QSize(12, 12))
                    else:
                        btn_delete.setText("🗑️")
                    btn_delete.clicked.connect(lambda checked, client_id=c['id'], nom=c['nom'], prenom=c['prenom']: 
                        self.delete_client(client_id, nom, prenom))
                    action_layout.addWidget(btn_delete)
                    
                    self.clients_table.setCellWidget(row, 6, action_widget)
                    
        except Exception as e:
            print(f"Erreur clients: {e}")
    
    def view_client(self, client_id):
        """Affiche les détails complets du client"""
        try:
            client = db.execute_one("""
                SELECT id, nom, prenom, email, telephone, profession,
                       type_piece, numero_piece, date_arrivee
                FROM visiteurs 
                WHERE id = %s
            """, (client_id,))
            
            if not client:
                MessageBox.warning(self, "Erreur", "Client non trouvé.")
                return
            
            dialog = QDialog(self)
            dialog.setWindowTitle(f"👤 Détails - {client['prenom']} {client['nom']}")
            dialog.setMinimumSize(550, 480)
            dialog.setModal(True)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(12)
            layout.setContentsMargins(24, 24, 24, 24)
            
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("border: none;")
            
            scroll_widget = QWidget()
            scroll_layout = QVBoxLayout(scroll_widget)
            scroll_layout.setSpacing(12)
            scroll_layout.setContentsMargins(0, 0, 0, 0)
            
            # Informations du client
            info_frame = QFrame()
            info_frame.setStyleSheet(f"""
                QFrame {{
                    background: {self.COLORS['bg']};
                    border-radius: 12px;
                    padding: 20px;
                }}
            """)
            info_layout = QVBoxLayout(info_frame)
            info_layout.setSpacing(10)
            
            section_title = QLabel("📋 Informations personnelles")
            section_title.setStyleSheet(f"""
                font-weight: 700;
                color: {self.COLORS['text']};
                font-size: 15px;
                padding-bottom: 8px;
                border-bottom: 2px solid {self.COLORS['border']};
            """)
            info_layout.addWidget(section_title)
            
            infos = [
                ("Nom complet", f"{client['prenom']} {client['nom']}"),
                ("Email", client['email'] or '-'),
                ("Téléphone", client['telephone'] or '-'),
                ("Profession", client['profession'] or '-'),
                ("Type de pièce", client['type_piece'] or '-'),
                ("Numéro de pièce", client['numero_piece'] or '-'),
                ("Date d'arrivée", client['date_arrivee'].strftime("%d/%m/%Y à %H:%M") if client['date_arrivee'] else '-')
            ]
            
            for label, value in infos:
                row = QHBoxLayout()
                row.setSpacing(12)
                lbl = QLabel(f"{label}:")
                lbl.setStyleSheet(f"""
                    font-weight: 600;
                    color: {self.COLORS['text']};
                    min-width: 130px;
                """)
                val = QLabel(value)
                val.setStyleSheet(f"color: {self.COLORS['text_secondary']};")
                row.addWidget(lbl)
                row.addWidget(val)
                row.addStretch()
                info_layout.addLayout(row)
            
            scroll_layout.addWidget(info_frame)
            
            # Photos
            photos_frame = QFrame()
            photos_frame.setStyleSheet(f"""
                QFrame {{
                    background: {self.COLORS['bg']};
                    border-radius: 12px;
                    padding: 20px;
                }}
            """)
            photos_layout = QVBoxLayout(photos_frame)
            photos_layout.setSpacing(10)
            
            photos_title = QLabel("📸 Pièce d'identité")
            photos_title.setStyleSheet(f"""
                font-weight: 700;
                color: {self.COLORS['text']};
                font-size: 15px;
                padding-bottom: 8px;
                border-bottom: 2px solid {self.COLORS['border']};
            """)
            photos_layout.addWidget(photos_title)
            
            recto_path = None
            verso_path = None
            
            for file in self.photos_dir.glob(f"client_{client_id}_recto.*"):
                recto_path = str(file)
                break
            for file in self.photos_dir.glob(f"client_{client_id}_verso.*"):
                verso_path = str(file)
                break
            
            if recto_path or verso_path:
                photos_grid = QHBoxLayout()
                photos_grid.setSpacing(20)
                photos_grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
                
                if recto_path:
                    recto_frame = QFrame()
                    recto_frame.setStyleSheet(f"""
                        border: 1px solid {self.COLORS['border']};
                        border-radius: 10px;
                        padding: 12px;
                        background: white;
                    """)
                    recto_layout = QVBoxLayout(recto_frame)
                    recto_layout.setSpacing(8)
                    recto_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    recto_label = QLabel("Recto")
                    recto_label.setStyleSheet(f"""
                        font-weight: 600;
                        color: {self.COLORS['text_secondary']};
                        font-size: 12px;
                    """)
                    recto_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    recto_layout.addWidget(recto_label)
                    
                    recto_pixmap = QPixmap(recto_path)
                    if not recto_pixmap.isNull():
                        recto_pixmap = recto_pixmap.scaled(220, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                        recto_image = QLabel()
                        recto_image.setPixmap(recto_pixmap)
                        recto_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        recto_layout.addWidget(recto_image)
                    else:
                        no_img = QLabel("Image non disponible")
                        no_img.setStyleSheet(f"color: {self.COLORS['text_secondary']};")
                        recto_layout.addWidget(no_img)
                    
                    photos_grid.addWidget(recto_frame)
                
                if verso_path:
                    verso_frame = QFrame()
                    verso_frame.setStyleSheet(f"""
                        border: 1px solid {self.COLORS['border']};
                        border-radius: 10px;
                        padding: 12px;
                        background: white;
                    """)
                    verso_layout = QVBoxLayout(verso_frame)
                    verso_layout.setSpacing(8)
                    verso_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    verso_label = QLabel("Verso")
                    verso_label.setStyleSheet(f"""
                        font-weight: 600;
                        color: {self.COLORS['text_secondary']};
                        font-size: 12px;
                    """)
                    verso_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    verso_layout.addWidget(verso_label)
                    
                    verso_pixmap = QPixmap(verso_path)
                    if not verso_pixmap.isNull():
                        verso_pixmap = verso_pixmap.scaled(220, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                        verso_image = QLabel()
                        verso_image.setPixmap(verso_pixmap)
                        verso_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        verso_layout.addWidget(verso_image)
                    else:
                        no_img = QLabel("Image non disponible")
                        no_img.setStyleSheet(f"color: {self.COLORS['text_secondary']};")
                        verso_layout.addWidget(no_img)
                    
                    photos_grid.addWidget(verso_frame)
                
                photos_layout.addLayout(photos_grid)
            else:
                no_photo = QLabel("📭 Aucune photo disponible")
                no_photo.setStyleSheet(f"""
                    color: {self.COLORS['text_secondary']};
                    font-size: 14px;
                    padding: 20px;
                """)
                no_photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
                photos_layout.addWidget(no_photo)
            
            scroll_layout.addWidget(photos_frame)
            scroll_layout.addStretch()
            scroll.setWidget(scroll_widget)
            layout.addWidget(scroll)
            
            # Bouton fermer
            btn_close = QPushButton("Fermer")
            btn_close.setStyleSheet(f"""
                QPushButton {{
                    background: {self.COLORS['primary']};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 12px 28px;
                    font-weight: 600;
                    min-height: 40px;
                    font-size: 14px;
                }}
                QPushButton:hover {{ background: {self.COLORS['primary_dark']}; }}
            """)
            btn_close.clicked.connect(dialog.accept)
            layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)
            
            dialog.exec()
            
        except Exception as e:
            MessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}")
    
    def edit_client(self, client_id):
        try:
            client = db.execute_one("SELECT * FROM visiteurs WHERE id = %s", (client_id,))
            if client:
                self.show_edit_client_form(client)
            else:
                MessageBox.warning(self, "Erreur", "Client non trouvé.")
        except Exception as e:
            MessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}")
    
    def delete_client(self, client_id, nom, prenom):
        reply = MessageBox.question(
            self,
            "🗑️ Supprimer le client",
            f"Êtes-vous sûr de vouloir supprimer {prenom} {nom} ?\n\n⚠️ Cette action est irréversible."
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                for file in self.photos_dir.glob(f"client_{client_id}_recto.*"):
                    try:
                        os.remove(file)
                    except:
                        pass
                for file in self.photos_dir.glob(f"client_{client_id}_verso.*"):
                    try:
                        os.remove(file)
                    except:
                        pass
                
                db.execute_query("DELETE FROM demandes WHERE visiteur_id = %s", (client_id,))
                db.execute_query("DELETE FROM messages WHERE visiteur_id = %s", (client_id,))
                db.execute_query("DELETE FROM visiteurs WHERE id = %s", (client_id,))
                
                MessageBox.information(self, "✅ Succès", f"Client {prenom} {nom} supprimé.")
                self.load_clients()
                
                if self.parent_window:
                    if hasattr(self.parent_window, 'load_dashboard'):
                        self.parent_window.load_dashboard()
                    
            except Exception as e:
                MessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}")
    
    def show_add_client_form(self):
        if not self.client_form_container:
            return
        
        if self.client_form:
            form_layout = self.client_form_container.layout()
            if form_layout is not None:
                form_layout.removeWidget(self.client_form)
            self.client_form.deleteLater()
            self.client_form = None
        
        self.client_form = ClientForm(self, None)
        self.client_form.back_to_list.connect(self.hide_client_form)
        self.client_form.client_saved.connect(self.on_client_saved)
        
        form_layout = self.client_form_container.layout()
        if form_layout is not None:
            form_layout.addWidget(self.client_form)
        
        self.client_form_container.show()
        assert self.client_stack is not None
        self.client_stack.setCurrentWidget(self.client_form_container)
    
    def show_edit_client_form(self, client_data):
        if not self.client_form_container:
            return
        
        if self.client_form:
            form_layout = self.client_form_container.layout()
            if form_layout is not None:
                form_layout.removeWidget(self.client_form)
            self.client_form.deleteLater()
            self.client_form = None
        
        self.client_form = ClientForm(self, client_data)
        self.client_form.back_to_list.connect(self.hide_client_form)
        self.client_form.client_saved.connect(self.on_client_saved)
        
        form_layout = self.client_form_container.layout()
        if form_layout is not None:
            form_layout.addWidget(self.client_form)
        
        self.client_form_container.show()
        assert self.client_stack is not None
        self.client_stack.setCurrentWidget(self.client_form_container)
    
    def hide_client_form(self):
        if self.client_form_container:
            self.client_form_container.hide()
        
        if self.client_stack:
            self.client_stack.setCurrentIndex(0)
        
        self.load_clients()
    
    def on_client_saved(self):
        self.load_clients()
        if self.parent_window:
            if hasattr(self.parent_window, 'load_dashboard'):
                self.parent_window.load_dashboard()
