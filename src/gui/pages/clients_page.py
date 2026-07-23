"""
Page Clients - Gestion des clients
SIGB-CI
"""
import os
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QMessageBox,
    QDialog, QLabel, QFrame, QScrollArea
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QPixmap

from ...database.connexion import db
from ..widgets.client_form import ClientForm


class ClientsPage(QWidget):
    """Page Gestion des clients"""
    
    client_saved = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.client_form = None
        self.client_stack = None
        self.client_form_container = None
        
        # Dossier des photos
        self.photos_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'photos'
        
        self.setup_ui()
        self.load_clients()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.client_stack = QStackedWidget()
        
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 16, 0, 16)
        list_layout.setSpacing(12)
        
        actions = QHBoxLayout()
        actions.setSpacing(10)
        
        btn_new = QPushButton("➕ Nouveau client")
        btn_new.setObjectName("actionBtn")
        btn_new.setStyleSheet("""
            QPushButton#actionBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                min-height: 36px;
            }
            QPushButton#actionBtn:hover { background: #4338CA; }
        """)
        btn_new.clicked.connect(self.show_add_client_form)
        actions.addWidget(btn_new)
        
        actions.addStretch()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.setObjectName("actionBtnSecondary")
        btn_refresh.setStyleSheet("""
            QPushButton#actionBtnSecondary {
                background: #F1F5F9;
                color: #334155;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                min-height: 36px;
            }
            QPushButton#actionBtnSecondary:hover { background: #E2E8F0; }
        """)
        btn_refresh.clicked.connect(self.load_clients)
        actions.addWidget(btn_refresh)
        
        list_layout.addLayout(actions)
        
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(6)
        self.clients_table.setHorizontalHeaderLabels(["Nom", "Prénom", "Email", "Téléphone", "Date", "Actions"])
        self.clients_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.clients_table.setShowGrid(False)
        self.clients_table.verticalHeader().setVisible(False)
        self.clients_table.setMinimumHeight(300)
        self.clients_table.setStyleSheet("""
            QTableWidget {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                gridline-color: #E2E8F0;
            }
            QHeaderView::section {
                background: #F8FAFC;
                padding: 10px 12px;
                border: none;
                border-bottom: 2px solid #E2E8F0;
                font-weight: 600;
                color: #64748B;
                font-size: 11px;
            }
        """)
        list_layout.addWidget(self.clients_table)
        
        self.client_form_container = QWidget()
        self.client_form_container.setObjectName("formContainer")
        self.client_form_container.setStyleSheet("background: #F8FAFC; border-radius: 12px;")
        form_layout = QVBoxLayout(self.client_form_container)
        form_layout.setContentsMargins(0, 16, 16, 16)
        form_layout.setSpacing(0)
        self.client_form_container.hide()
        
        self.client_stack.addWidget(list_widget)
        self.client_stack.addWidget(self.client_form_container)
        
        layout.addWidget(self.client_stack)
    
    def load_clients(self):
        try:
            clients = db.execute_query("""
                SELECT id, nom, prenom, email, telephone, date_arrivee
                FROM visiteurs
                ORDER BY date_arrivee DESC
                LIMIT 50
            """)
            
            self.clients_table.setRowCount(len(clients) if clients else 0)
            if clients:
                for row, c in enumerate(clients):
                    self.clients_table.setItem(row, 0, QTableWidgetItem(c['nom']))
                    self.clients_table.setItem(row, 1, QTableWidgetItem(c['prenom']))
                    self.clients_table.setItem(row, 2, QTableWidgetItem(c['email'] or '-'))
                    self.clients_table.setItem(row, 3, QTableWidgetItem(c['telephone'] or '-'))
                    self.clients_table.setItem(row, 4, QTableWidgetItem(
                        c['date_arrivee'].strftime("%d/%m/%Y") if c['date_arrivee'] else ""
                    ))
                    
                    # Widget des actions
                    action_widget = QWidget()
                    action_layout = QHBoxLayout(action_widget)
                    action_layout.setContentsMargins(4, 4, 4, 4)
                    action_layout.setSpacing(4)
                    
                    # Bouton Voir
                    btn_view = QPushButton("👁")
                    btn_view.setStyleSheet("""
                        QPushButton {
                            background: #3B82F6;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            padding: 4px 8px;
                            font-size: 12px;
                            min-height: 28px;
                        }
                        QPushButton:hover { background: #2563EB; }
                    """)
                    btn_view.setToolTip("Voir les détails du client")
                    btn_view.clicked.connect(lambda checked, client_id=c['id']: self.view_client(client_id))
                    action_layout.addWidget(btn_view)
                    
                    # Bouton Modifier
                    btn_edit = QPushButton("✏️")
                    btn_edit.setStyleSheet("""
                        QPushButton {
                            background: #F59E0B;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            padding: 4px 8px;
                            font-size: 12px;
                            min-height: 28px;
                        }
                        QPushButton:hover { background: #D97706; }
                    """)
                    btn_edit.setToolTip("Modifier le client")
                    btn_edit.clicked.connect(lambda checked, client_id=c['id']: self.edit_client(client_id))
                    action_layout.addWidget(btn_edit)
                    
                    # Bouton Supprimer
                    btn_delete = QPushButton("🗑️")
                    btn_delete.setStyleSheet("""
                        QPushButton {
                            background: #EF4444;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            padding: 4px 8px;
                            font-size: 12px;
                            min-height: 28px;
                        }
                        QPushButton:hover { background: #DC2626; }
                    """)
                    btn_delete.setToolTip("Supprimer le client")
                    btn_delete.clicked.connect(lambda checked, client_id=c['id'], nom=c['nom'], prenom=c['prenom']: 
                        self.delete_client(client_id, nom, prenom))
                    action_layout.addWidget(btn_delete)
                    
                    action_layout.addStretch()
                    
                    self.clients_table.setCellWidget(row, 5, action_widget)
                    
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
                QMessageBox.warning(self, "Erreur", "Client non trouvé.", QMessageBox.StandardButton.Ok)
                return
            
            # Créer la fenêtre de dialogue
            dialog = QDialog(self)
            dialog.setWindowTitle(f"👤 Détails du client - {client['prenom']} {client['nom']}")
            dialog.setMinimumSize(500, 450)
            dialog.setModal(True)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(12)
            layout.setContentsMargins(20, 20, 20, 20)
            
            # Scroll area
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("border: none;")
            
            scroll_widget = QWidget()
            scroll_layout = QVBoxLayout(scroll_widget)
            scroll_layout.setSpacing(10)
            
            # Informations du client
            info_frame = QFrame()
            info_frame.setStyleSheet("""
                QFrame {
                    background: #F8FAFC;
                    border-radius: 10px;
                    padding: 16px;
                }
            """)
            info_layout = QVBoxLayout(info_frame)
            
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
                lbl = QLabel(f"{label}:")
                lbl.setStyleSheet("font-weight: 600; color: #334155; min-width: 120px;")
                val = QLabel(value)
                val.setStyleSheet("color: #0F172A;")
                row.addWidget(lbl)
                row.addWidget(val)
                row.addStretch()
                info_layout.addLayout(row)
            
            scroll_layout.addWidget(info_frame)
            
            # Photos
            photos_frame = QFrame()
            photos_frame.setStyleSheet("""
                QFrame {
                    background: #F8FAFC;
                    border-radius: 10px;
                    padding: 16px;
                }
            """)
            photos_layout = QVBoxLayout(photos_frame)
            
            photos_label = QLabel("📸 Pièce d'identité")
            photos_label.setStyleSheet("font-weight: 600; color: #0F172A; font-size: 14px;")
            photos_layout.addWidget(photos_label)
            
            # Chercher les photos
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
                photos_grid.setSpacing(16)
                
                if recto_path:
                    recto_frame = QFrame()
                    recto_frame.setStyleSheet("border: 1px solid #E2E8F0; border-radius: 8px; padding: 8px;")
                    recto_layout = QVBoxLayout(recto_frame)
                    
                    recto_label = QLabel("Recto")
                    recto_label.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
                    recto_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    recto_layout.addWidget(recto_label)
                    
                    recto_pixmap = QPixmap(recto_path)
                    if not recto_pixmap.isNull():
                        recto_pixmap = recto_pixmap.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                        recto_image = QLabel()
                        recto_image.setPixmap(recto_pixmap)
                        recto_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        recto_layout.addWidget(recto_image)
                    else:
                        recto_layout.addWidget(QLabel("Image non disponible"))
                    
                    photos_grid.addWidget(recto_frame)
                
                if verso_path:
                    verso_frame = QFrame()
                    verso_frame.setStyleSheet("border: 1px solid #E2E8F0; border-radius: 8px; padding: 8px;")
                    verso_layout = QVBoxLayout(verso_frame)
                    
                    verso_label = QLabel("Verso")
                    verso_label.setStyleSheet("font-weight: 600; color: #334155; font-size: 12px;")
                    verso_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    verso_layout.addWidget(verso_label)
                    
                    verso_pixmap = QPixmap(verso_path)
                    if not verso_pixmap.isNull():
                        verso_pixmap = verso_pixmap.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                        verso_image = QLabel()
                        verso_image.setPixmap(verso_pixmap)
                        verso_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        verso_layout.addWidget(verso_image)
                    else:
                        verso_layout.addWidget(QLabel("Image non disponible"))
                    
                    photos_grid.addWidget(verso_frame)
                
                photos_layout.addLayout(photos_grid)
            else:
                no_photo = QLabel("📭 Aucune photo disponible")
                no_photo.setStyleSheet("color: #94A3B8; font-size: 13px; padding: 10px;")
                no_photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
                photos_layout.addWidget(no_photo)
            
            scroll_layout.addWidget(photos_frame)
            
            scroll_layout.addStretch()
            scroll.setWidget(scroll_widget)
            layout.addWidget(scroll)
            
            # Bouton fermer
            btn_close = QPushButton("Fermer")
            btn_close.setStyleSheet("""
                QPushButton {
                    background: #4F46E5;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 20px;
                    font-weight: 600;
                    min-height: 36px;
                }
                QPushButton:hover { background: #4338CA; }
            """)
            btn_close.clicked.connect(dialog.accept)
            layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)
            
            dialog.exec()
            
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def edit_client(self, client_id):
        """Ouvre le formulaire d'édition du client"""
        try:
            client = db.execute_one("SELECT * FROM visiteurs WHERE id = %s", (client_id,))
            if client:
                self.show_edit_client_form(client)
            else:
                QMessageBox.warning(self, "Erreur", "Client non trouvé.", QMessageBox.StandardButton.Ok)
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def delete_client(self, client_id, nom, prenom):
        """Supprime un client après confirmation"""
        reply = QMessageBox.question(
            self,
            "🗑️ Supprimer le client",
            f"Êtes-vous sûr de vouloir supprimer {prenom} {nom} ?\n\n"
            "⚠️ Cette action est irréversible et supprimera également toutes les demandes associées.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Supprimer les photos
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
                
                # Supprimer de la base
                db.execute_query("DELETE FROM demandes WHERE visiteur_id = %s", (client_id,))
                db.execute_query("DELETE FROM messages WHERE visiteur_id = %s", (client_id,))
                db.execute_query("DELETE FROM visiteurs WHERE id = %s", (client_id,))
                
                QMessageBox.information(self, "✅ Succès", f"Client {prenom} {nom} supprimé.", QMessageBox.StandardButton.Ok)
                self.load_clients()
                
                # Vérifier si la méthode load_dashboard existe avant de l'appeler
                if self.parent_window:
                    if hasattr(self.parent_window, 'load_dashboard'):
                        self.parent_window.load_dashboard()
                    
            except Exception as e:
                QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def show_add_client_form(self):
        """Ouvre le formulaire d'ajout de client"""
        if not self.client_form_container:
            return
        
        if self.client_form:
            if self.client_form_container.layout():
                self.client_form_container.layout().removeWidget(self.client_form) # type: ignore
            self.client_form.deleteLater()
            self.client_form = None
        
        self.client_form = ClientForm(self, None)
        self.client_form.back_to_list.connect(self.hide_client_form)
        self.client_form.client_saved.connect(self.on_client_saved)
        
        if self.client_form_container.layout():
            self.client_form_container.layout().addWidget(self.client_form) # type: ignore
        
        self.client_form_container.show()
        assert self.client_stack is not None
        self.client_stack.setCurrentWidget(self.client_form_container)
    
    def show_edit_client_form(self, client_data):
        """Ouvre le formulaire d'édition d'un client"""
        if not self.client_form_container:
            return
        
        if self.client_form:
            if self.client_form_container.layout():
                self.client_form_container.layout().removeWidget(self.client_form) # type: ignore
            self.client_form.deleteLater()
            self.client_form = None
        
        self.client_form = ClientForm(self, client_data)
        self.client_form.back_to_list.connect(self.hide_client_form)
        self.client_form.client_saved.connect(self.on_client_saved)
        
        if self.client_form_container.layout():
            self.client_form_container.layout().addWidget(self.client_form) # type: ignore
        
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