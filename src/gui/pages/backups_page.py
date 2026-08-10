"""
Page Sauvegardes - Gestion des sauvegardes
SIGB-CI Gestion des Clients - Design moderne
"""
import os
import sys
import shutil
import zipfile
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QMessageBox,
    QScrollArea, QGroupBox, QListWidget, QListWidgetItem,
    QProgressBar, QApplication, QSizePolicy,
)
from PySide6.QtCore import QSize, Qt, QTimer, QEventLoop
from PySide6.QtGui import QColor, QDesktopServices, QFont, QPalette
from PySide6.QtCore import QUrl

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.utils.exporter import exporter
from src.backup.backup_manager import backup_manager
from src.backup.cloud_storage import cloud_storage
from src.utils.message_box import MessageBox  # ✅ Import de MessageBox
from src.gui.style import get_app_theme

try:
    import qtawesome as qta
    HAS_QT_AWESOME = True
except ImportError:
    HAS_QT_AWESOME = False


class BackupsPage(QWidget):
    """Page Sauvegardes - Design moderne"""
    
    # Couleurs harmonisées avec le thème global SIGB-CI
    COLORS = get_app_theme()
    COLORS.update({
        'primary_gradient': 'qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2563EB, stop:1 #3B82F6)',
        'card_bg': '#FFFFFF',
    })
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        
        self.photos_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'photos'
        self.backup_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'backups'
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        self.is_backup_running = False
        self.is_cloud_backup_running = False
        
        self.progress_container = None
        self.progress_bar = None
        self.progress_label = None
        self._data_loaded = False
        
        self.setup_ui()
        self.apply_styles()
    
    def apply_styles(self):
        """Applique les styles CSS - Design moderne (sans box-shadow)"""
        self.setStyleSheet(f"""
            QWidget#backupsContainer {{
                background: transparent;
            }}
            
            /* En-tête */
            QFrame#header {{
                background: {self.COLORS['white']};
                border-bottom: 1px solid {self.COLORS['border']};
                padding: 16px 32px;
                border-radius: 0px;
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
            
            /* === BOUTONS AVEC COULEURS === */
            
            /* Bouton Exporter en local - Primaire */
            QPushButton#backupBtn {{
                background: {self.COLORS['primary_gradient']};
                color: white;
                border: 2px solid #2563EB;
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 700;
                min-height: 50px;
                min-width: 190px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#backupBtn:hover {{
                background: {self.COLORS['primary_light']};
            }}
            QPushButton#backupBtn:pressed {{
                background: {self.COLORS['primary_dark']};
            }}
            QPushButton#backupBtn:focus {{
                outline: none;
                border: 2px solid {self.COLORS['focus_ring']};
            }}
            QPushButton#backupBtn:disabled {{
                background: {self.COLORS['text_light']};
            }}
            
            /* Bouton Cloud - Orange */
            QPushButton#cloudBtn {{
                background: {self.COLORS['warning']};
                color: white;
                border: 2px solid #D97706;
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 700;
                min-height: 50px;
                min-width: 220px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#cloudBtn:hover {{
                background: {self.COLORS['warning_hover']};
            }}
            QPushButton#cloudBtn:pressed {{
                background: #B45309;
            }}
            QPushButton#cloudBtn:focus {{
                outline: none;
                border: 2px solid #FED7AA;
            }}
            QPushButton#cloudBtn:disabled {{
                background: {self.COLORS['text_light']};
            }}
            
            /* Bouton Ouvrir - Succès */
            QPushButton#viewBtn {{
                background: {self.COLORS['success']};
                color: white;
                border: 2px solid #16A34A;
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 700;
                min-height: 50px;
                min-width: 190px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#viewBtn:hover {{
                background: {self.COLORS['success_hover']};
            }}
            QPushButton#viewBtn:pressed {{
                background: #15803D;
            }}
            QPushButton#viewBtn:focus {{
                outline: none;
                border: 2px solid #BBF7D0;
            }}
            
            /* Bouton Supprimer - Danger */
            QPushButton#deleteBtn {{
                background: {self.COLORS['danger']};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 6px 16px;
                font-size: 13px;
                font-weight: 600;
                min-height: 34px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#deleteBtn:hover {{
                background: {self.COLORS['danger_hover']};
            }}
            QPushButton#deleteBtn:pressed {{
                background: #B91C1C;
            }}
            
            /* Liste des sauvegardes */
            QListWidget {{
                background: {self.COLORS['white']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 8px;
                min-height: 200px;
            }}
            QListWidget::item {{
                padding: 16px 18px;
                border-radius: 10px;
                border: 1px solid transparent;
                border-bottom: 1px solid #F1F5F9;
                margin: 4px 0;
                min-height: 54px;
            }}
            QListWidget::item:selected {{
                background: #EEF2FF;
                border: 1px solid #C7D2FE;
            }}
            QListWidget::item:hover {{
                background: #F1F5F9;
            }}
            QListWidget::item:selected {{
                background: #EEF2FF;
                border-left: 3px solid {self.COLORS['primary']};
            }}

            QFrame#backupItemCard {{
                background: {self.COLORS['white']};
                border: 1px solid {self.COLORS['border']};
                border-radius: 10px;
            }}
            QFrame#backupItemCard:hover {{
                background: #F8FAFC;
                border-color: #CBD5E1;
            }}
            QLabel#backupNameLabel {{
                color: {self.COLORS['text']};
                font-size: 14px;
                font-weight: 600;
                background: transparent;
            }}
            QLabel#backupMetaLabel {{
                color: {self.COLORS['text_secondary']};
                font-size: 12px;
                font-weight: 500;
                background: transparent;
            }}
            QLabel#backupPrimaryBadge {{
                background: #EEF2FF;
                color: {self.COLORS['primary']};
                border-radius: 20px;
                padding: 2px 12px;
                font-size: 11px;
                font-weight: 600;
            }}
            QLabel#backupSuccessBadge {{
                background: #DCFCE7;
                color: {self.COLORS['success']};
                border-radius: 20px;
                padding: 2px 12px;
                font-size: 11px;
                font-weight: 600;
            }}
            
            /* Progress Bar */
            QProgressBar {{
                border: none;
                border-radius: 8px;
                background: {self.COLORS['surface_muted']};
                height: 12px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background: {self.COLORS['primary_gradient']};
                border-radius: 8px;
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
            
            /* Status Frame */
            QFrame#statusFrame {{
                background: #F1F5F9;
                border-radius: 10px;
                padding: 10px 16px;
                margin-top: 8px;
            }}
            QLabel#statusLabel {{
                font-size: 13px;
                font-weight: 500;
                background: transparent;
            }}
            QLabel#statusLabel[status="success"] {{
                color: {self.COLORS['success']};
            }}
            QLabel#statusLabel[status="error"] {{
                color: {self.COLORS['danger']};
            }}
            QLabel#statusLabel[status="info"] {{
                color: {self.COLORS['warning']};
            }}
            
            /* Progress Container */
            QFrame#progressContainer {{
                background: {self.COLORS['white']};
                border-radius: 12px;
                padding: 16px 20px;
                margin-top: 8px;
                border: 1px solid {self.COLORS['border']};
            }}
            QLabel#progressLabel {{
                font-size: 14px;
                color: {self.COLORS['text']};
                font-weight: 500;
                background: transparent;
            }}
            
            /* Badge */
            QLabel#badge {{
                background: #EEF2FF;
                color: {self.COLORS['primary']};
                border-radius: 20px;
                padding: 2px 12px;
                font-size: 11px;
                font-weight: 600;
            }}
        """)
    
    def setup_ui(self):
        self.setObjectName("backupsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === CONTENU SCROLLABLE ===
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(24)
        scroll_layout.setContentsMargins(32, 24, 32, 32)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # === GROUPBOX ACTIONS ===
        group_actions = QGroupBox("📦 Actions")
        actions_layout = QHBoxLayout(group_actions)
        actions_layout.setContentsMargins(24, 20, 24, 20)
        actions_layout.setSpacing(16)
        
        self.btn_backup = QPushButton("📦 Exporter en local")
        self.btn_backup.setObjectName("backupBtn")
        self.btn_backup.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_backup.setMinimumHeight(50)
        self.btn_backup.setMinimumWidth(190)
        self.btn_backup.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2563EB, stop:1 #3B82F6);
                color: white;
                border: 2px solid #2563EB;
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: #3B82F6;
            }
            QPushButton:pressed {
                background: #1D4ED8;
            }
        """)
        self.btn_backup.clicked.connect(self.do_backup)
        actions_layout.addWidget(self.btn_backup)
        
        self.btn_cloud = QPushButton("☁️ Exporter vers le cloud")
        self.btn_cloud.setObjectName("cloudBtn")
        self.btn_cloud.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cloud.setMinimumHeight(50)
        self.btn_cloud.setMinimumWidth(220)
        self.btn_cloud.setStyleSheet("""
            QPushButton {
                background: #F59E0B;
                color: white;
                border: 2px solid #D97706;
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: #D97706;
            }
            QPushButton:pressed {
                background: #B45309;
            }
        """)
        self.btn_cloud.clicked.connect(self.do_cloud_backup)
        actions_layout.addWidget(self.btn_cloud)
        
        self.btn_view = QPushButton("📂 Ouvrir le dossier")
        self.btn_view.setObjectName("viewBtn")
        self.btn_view.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_view.setMinimumHeight(50)
        self.btn_view.setMinimumWidth(190)
        self.btn_view.setStyleSheet("""
            QPushButton {
                background: #16A34A;
                color: white;
                border: 2px solid #16A34A;
                border-radius: 12px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: #15803D;
            }
            QPushButton:pressed {
                background: #166534;
            }
        """)
        self.btn_view.clicked.connect(self.open_backup_folder)
        actions_layout.addWidget(self.btn_view)
        
        actions_layout.addStretch()
        scroll_layout.addWidget(group_actions)
        
        # === PROGRESS CONTAINER ===
        self.progress_container = QFrame()
        self.progress_container.setObjectName("progressContainer")
        progress_layout = QVBoxLayout(self.progress_container)
        progress_layout.setSpacing(10)
        
        self.progress_label = QLabel("🔄 En attente...")
        self.progress_label.setObjectName("progressLabel")
        progress_layout.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_container.setVisible(False)
        scroll_layout.addWidget(self.progress_container)
        
        # === GROUPBOX LISTE DES SAUVEGARDES ===
        group_list = QGroupBox("📋 Sauvegardes existantes")
        list_layout = QVBoxLayout(group_list)
        list_layout.setContentsMargins(20, 16, 20, 20)
        list_layout.setSpacing(12)
        
        self.backup_list = QListWidget()
        self.backup_list.setMinimumHeight(280)
        self.backup_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.backup_list.setWordWrap(True)
        self.backup_list.setUniformItemSizes(False)
        self.backup_list.setStyleSheet("""
            QListWidget {
                background: white;
                border: 1px solid #CBD5E1;
                border-radius: 12px;
                padding: 6px;
                min-height: 280px;
                font-size: 14px;
            }
        """)
        list_layout.addWidget(self.backup_list)
        
        # Status
        status_frame = QFrame()
        status_frame.setObjectName("statusFrame")
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(0, 0, 0, 0)
        
        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setProperty("status", "success")
        self.style().polish(self.status_label)
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        
        list_layout.addWidget(status_frame)
        
        scroll_layout.addWidget(group_list)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)
    
    def set_status(self, text, status_type="success"):
        self.status_label.setText(text)
        self.status_label.setProperty("status", status_type)
        self.style().polish(self.status_label)
    
    def update_progress(self, value, text):
        if self.progress_container:
            self.progress_container.setVisible(True)
        if self.progress_bar:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(value)
        if self.progress_label:
            self.progress_label.setText(text)
        QApplication.processEvents()
    
    def get_demandes_data(self):
        try:
            demandes = db.execute_query("""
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
                ORDER BY d.date_creation DESC
                LIMIT 1000
            """)
            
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
                result.append({
                    'Client': f"{d['client_prenom']} {d['client_nom']}",
                    'Email': d['client_email'] or '',
                    'Téléphone': d['client_telephone'] or '',
                    'Profession': d['client_profession'] or '',
                    'Type de demande': d['type_demande'],
                    'Description': d.get('description', ''),
                    'Statut': statut_labels.get(d['statut'], d['statut']),
                    'Date': d['date_creation'].strftime("%d/%m/%Y %H:%M") if d['date_creation'] else ''
                })
            
            return result
            
        except Exception as e:
            print(f"Erreur récupération données: {e}")
            return []
    
    def copy_client_photos(self, client_id, backup_photos_dir):
        copied_files = []
        if client_id:
            for file in self.photos_dir.glob(f"client_{client_id}_recto.*"):
                dest = backup_photos_dir / file.name
                shutil.copy2(file, dest)
                copied_files.append(file.name)
            for file in self.photos_dir.glob(f"client_{client_id}_verso.*"):
                dest = backup_photos_dir / file.name
                shutil.copy2(file, dest)
                copied_files.append(file.name)
        return copied_files
    
    def do_backup(self):
        if self.is_backup_running:
            return
        
        reply = MessageBox.question(  # ✅ Utilisation de MessageBox
            self,
            "📦 Sauvegarde locale",
            "Voulez-vous exporter toutes les demandes et les pièces scannées en local ?"
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        self.is_backup_running = True
        self.btn_backup.setEnabled(False)
        self.btn_backup.setText("⏳ Export en cours...")
        
        if self.progress_container:
            self.progress_container.setVisible(True)
        if self.progress_bar:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
        if self.progress_label:
            self.progress_label.setText("🔄 Initialisation de la sauvegarde...")
        self.set_status("⏳ Export en cours...", "info")
        QApplication.processEvents()
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_folder = self.backup_dir / f"backup_{timestamp}"
            backup_folder.mkdir(parents=True, exist_ok=True)
            
            export_folder = backup_folder / "export"
            export_folder.mkdir(parents=True, exist_ok=True)
            
            photos_folder = backup_folder / "photos"
            photos_folder.mkdir(parents=True, exist_ok=True)
            
            self.update_progress(10, "📊 Récupération des demandes...")
            
            data = self.get_demandes_data()
            
            if not data:
                MessageBox.warning(  # ✅ Utilisation de MessageBox
                    self,
                    "⚠️ Aucune donnée",
                    "Aucune demande à exporter."
                )
                self.is_backup_running = False
                self.btn_backup.setEnabled(True)
                self.btn_backup.setText("📦 Exporter en local")
                if self.progress_container:
                    self.progress_container.setVisible(False)
                self.set_status("", "success")
                return
            
            self.update_progress(30, f"📊 Export de {len(data)} demandes en Excel...")
            
            excel_filename = export_folder / f"demandes_{timestamp}.xlsx"
            exporter.export_demandes_to_excel(data, str(excel_filename), "Liste complète des demandes")
            
            self.update_progress(50, "📸 Recherche des pièces scannées...")
            
            demandes_with_photos = db.execute_query("""
                SELECT DISTINCT d.visiteur_id
                FROM demandes d
                WHERE d.visiteur_id IS NOT NULL
            """)
            
            total_clients = len(demandes_with_photos) if demandes_with_photos else 0
            photos_copied = 0
            clients_with_photos = 0
            current = 0
            
            if total_clients > 0:
                for row in demandes_with_photos: # type: ignore
                    client_id = row['visiteur_id']
                    current += 1
                    progress = 50 + int((current / total_clients) * 40)
                    self.update_progress(progress, f"📸 Copie des photos client {current}/{total_clients}...")
                    
                    copied = self.copy_client_photos(client_id, photos_folder)
                    if copied:
                        clients_with_photos += 1
                        photos_copied += len(copied)
            else:
                self.update_progress(90, "✅ Aucune photo à copier")
            
            self.update_progress(95, "📝 Génération du rapport...")
            
            info_file = backup_folder / "info.txt"
            with open(info_file, 'w', encoding='utf-8') as f:
                f.write(f"=== SAUVEGARDE SIGB-CI ===\n")
                f.write(f"Date: {datetime.now().strftime('%d/%m/%Y à %H:%M')}\n")
                f.write(f"Demandes exportées: {len(data)}\n")
                f.write(f"Photos copiées: {photos_copied}\n")
                f.write(f"Clients avec photos: {clients_with_photos}\n")
                f.write(f"Dossier: {backup_folder}\n")
            
            self.update_progress(100, "✅ Sauvegarde terminée !")
            self.set_status("✅ Sauvegarde locale terminée !", "success")
            
            MessageBox.information(  # ✅ Utilisation de MessageBox
                self,
                "✅ Succès",
                f"Sauvegarde locale terminée avec succès !\n\n"
                f"📊 Demandes exportées: {len(data)}\n"
                f"📸 Photos copiées: {photos_copied}\n"
                f"📁 Dossier: {backup_folder}"
            )
            
            self.load_backups()
            if self.progress_container:
                self.progress_container.setVisible(False)
            
        except Exception as e:
            self.set_status(f"❌ Erreur: {str(e)}", "error")
            self.update_progress(100, f"❌ Erreur: {str(e)}")
            MessageBox.critical(  # ✅ Utilisation de MessageBox
                self,
                "❌ Erreur",
                f"Erreur lors de la sauvegarde:\n{str(e)}"
            )
        finally:
            self.is_backup_running = False
            self.btn_backup.setEnabled(True)
            self.btn_backup.setText("📦 Exporter en local")
    
    def do_cloud_backup(self):
        if self.is_cloud_backup_running:
            return
        
        reply = MessageBox.question(  # ✅ Utilisation de MessageBox
            self,
            "☁️ Sauvegarde vers le cloud",
            "Voulez-vous exporter la base de données et les photos vers Google Drive ?\n\n"
            "La sauvegarde sera compressée et uploadée."
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        self.is_cloud_backup_running = True
        self.btn_cloud.setEnabled(False)
        self.btn_cloud.setText("⏳ Upload en cours...")
        
        if self.progress_container:
            self.progress_container.setVisible(True)
        if self.progress_bar:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
        if self.progress_label:
            self.progress_label.setText("☁️ Initialisation de la sauvegarde cloud...")
        self.set_status("⏳ Upload vers le cloud...", "info")
        QApplication.processEvents()
        
        try:
            self.update_progress(10, "💾 Sauvegarde de la base de données...")
            
            db_backup_result = backup_manager.create_backup(backup_type='quotidienne', upload_cloud=False)
            
            if not db_backup_result.get('success', False):
                raise Exception(f"Erreur sauvegarde DB: {db_backup_result.get('message', '')}")
            
            db_backup_path = db_backup_result.get('path')
            
            if not db_backup_path:
                raise Exception("Chemin de sauvegarde DB introuvable")
            
            self.update_progress(30, "📊 Export des demandes en Excel...")
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            temp_dir = self.backup_dir / f"cloud_temp_{timestamp}"
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            excel_filename = temp_dir / f"demandes_{timestamp}.xlsx"
            data = self.get_demandes_data()
            
            if data:
                exporter.export_demandes_to_excel(data, str(excel_filename), "Liste complète des demandes")
            
            self.update_progress(50, "📸 Copie des photos...")
            
            photos_dir_temp = temp_dir / "photos"
            photos_dir_temp.mkdir(parents=True, exist_ok=True)
            
            photos_copied = 0
            for photo_file in self.photos_dir.glob("client_*.*"):
                dest = photos_dir_temp / photo_file.name
                shutil.copy2(photo_file, dest)
                photos_copied += 1
            
            self.update_progress(70, f"📸 {photos_copied} photos copiées")
            
            shutil.copy2(db_backup_path, temp_dir / os.path.basename(db_backup_path))
            
            self.update_progress(80, "📦 Compression des fichiers...")
            
            zip_filename = temp_dir / f"backup_sigbci_{timestamp}.zip"
            
            with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file in temp_dir.rglob('*'):
                    if file.is_file() and file != zip_filename:
                        arcname = file.relative_to(temp_dir)
                        zipf.write(file, arcname)
            
            self.update_progress(90, "☁️ Upload vers Google Drive...")
            
            cloud_result = cloud_storage.upload_file(zip_filename, zip_filename.name)
            
            if cloud_result.get('success', False):
                self.update_progress(100, "✅ Sauvegarde cloud terminée !")
                self.set_status("✅ Sauvegarde cloud réussie !", "success")
                
                MessageBox.information(  # ✅ Utilisation de MessageBox
                    self,
                    "✅ Succès",
                    f"Sauvegarde vers le cloud terminée avec succès !\n\n"
                    f"📊 Demandes exportées: {len(data) if data else 0}\n"
                    f"📸 Photos copiées: {photos_copied}\n"
                    f"📁 Fichier: {zip_filename.name}\n"
                    f"☁️ Google Drive: {cloud_result.get('link', 'Vérifiez votre Drive')}"
                )
            else:
                raise Exception(cloud_result.get('message', "Erreur lors de l'upload"))
            
            shutil.rmtree(temp_dir)
            
            if self.progress_container:
                self.progress_container.setVisible(False)
            
        except Exception as e:
            self.set_status(f"❌ Erreur: {str(e)}", "error")
            self.update_progress(100, f"❌ Erreur: {str(e)}")
            MessageBox.critical(  # ✅ Utilisation de MessageBox
                self,
                "❌ Erreur",
                f"Erreur lors de la sauvegarde cloud:\n{str(e)}"
            )
        finally:
            self.is_cloud_backup_running = False
            self.btn_cloud.setEnabled(True)
            self.btn_cloud.setText("☁️ Exporter vers le cloud")
    
    def open_backup_folder(self):
        try:
            if self.backup_dir and os.path.exists(self.backup_dir):
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.backup_dir)))
            else:
                MessageBox.warning(  # ✅ Utilisation de MessageBox
                    self,
                    "⚠️ Dossier introuvable",
                    "Le dossier des sauvegardes n'existe pas."
                )
        except Exception as e:
            MessageBox.critical(  # ✅ Utilisation de MessageBox
                self,
                "❌ Erreur",
                f"Erreur: {str(e)}"
            )
    
    def load_backups(self):
        self.backup_list.clear()
        
        try:
            backups = []
            
            for item in self.backup_dir.iterdir():
                if item.is_dir() and item.name.startswith('backup_'):
                    info_file = item / 'info.txt'
                    if info_file.exists():
                        with open(info_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        date_str = item.name.replace('backup_', '').replace('_', ' ').replace('-', '/')
                        date_str = f"{date_str[:4]}/{date_str[4:6]}/{date_str[6:8]} {date_str[9:11]}:{date_str[11:13]}"
                        
                        demandes_count = 0
                        photos_count = 0
                        for line in content.split('\n'):
                            if 'Demandes exportées:' in line:
                                try:
                                    demandes_count = int(line.split(':')[1].strip())
                                except:
                                    demandes_count = 0
                            if 'Photos copiées:' in line:
                                try:
                                    photos_count = int(line.split(':')[1].strip())
                                except:
                                    photos_count = 0
                        
                        backups.append({
                            'name': item.name,
                            'path': item,
                            'date': date_str,
                            'demandes': demandes_count,
                            'photos': photos_count
                        })
            
            backups.sort(key=lambda x: x['name'], reverse=True)
            
            if not backups:
                item = QListWidgetItem("📭 Aucune sauvegarde disponible")
                item.setForeground(QColor("#94A3B8"))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.backup_list.addItem(item)
                return
            
            for backup in backups:
                item_widget = QFrame()
                item_widget.setObjectName("backupItemCard")
                item_widget.setStyleSheet(f"""
                    QFrame {{
                        background: {self.COLORS['white']};
                        border: 1px solid {self.COLORS['border']};
                        border-radius: 10px;
                    }}
                """)
                item_widget.setMinimumHeight(68)
                
                item_layout = QHBoxLayout(item_widget)
                item_layout.setContentsMargins(12, 8, 12, 8)
                item_layout.setSpacing(12)
                
                # Info
                info_layout = QVBoxLayout()
                info_layout.setSpacing(2)
                
                name_label = QLabel(f"📁 {backup['name']}")
                name_label.setObjectName("backupNameLabel")
                name_label.setStyleSheet(
                    f"color: {self.COLORS['text']}; font-size: 14px; font-weight: 600; background: transparent;"
                )
                info_layout.addWidget(name_label)
                
                # Détails avec badges
                details_layout = QHBoxLayout()
                details_layout.setSpacing(12)
                
                date_label = QLabel(f"📅 {backup['date']}")
                date_label.setObjectName("backupMetaLabel")
                date_label.setStyleSheet(
                    f"color: {self.COLORS['text_secondary']}; font-size: 12px; font-weight: 500; background: transparent;"
                )
                details_layout.addWidget(date_label)
                
                badge1 = QLabel(f"📊 {backup['demandes']}")
                badge1.setObjectName("backupPrimaryBadge")
                badge1.setStyleSheet(
                    f"background: #EEF2FF; color: {self.COLORS['primary']}; border-radius: 20px; padding: 2px 12px; font-size: 11px; font-weight: 600;"
                )
                details_layout.addWidget(badge1)
                
                badge2 = QLabel(f"📸 {backup['photos']}")
                badge2.setObjectName("backupSuccessBadge")
                badge2.setStyleSheet(
                    f"background: #DCFCE7; color: {self.COLORS['success']}; border-radius: 20px; padding: 2px 12px; font-size: 11px; font-weight: 600;"
                )
                details_layout.addWidget(badge2)
                
                details_layout.addStretch()
                info_layout.addLayout(details_layout)
                
                item_layout.addLayout(info_layout)
                item_layout.addStretch()
                
                btn_delete = QPushButton()
                btn_delete.setObjectName("deleteBtn")
                btn_delete.setFixedSize(36, 36)
                btn_delete.setToolTip("Supprimer cette sauvegarde")
                btn_delete.setStyleSheet(f"""
                    QPushButton {{
                        background: {self.COLORS['danger']};
                        color: white;
                        border: none;
                        border-radius: 8px;
                        font-size: 14px;
                        font-weight: 700;
                    }}
                    QPushButton:hover {{
                        background: {self.COLORS['danger_hover']};
                    }}
                    QPushButton:pressed {{
                        background: #B91C1C;
                    }}
                """)
                if HAS_QT_AWESOME:
                    btn_delete.setIcon(qta.icon('fa5s.trash-alt', color='white'))
                    btn_delete.setIconSize(QSize(14, 14))
                else:
                    btn_delete.setText("×")
                btn_delete.clicked.connect(lambda checked, p=backup['path']: self.delete_backup(p))
                item_layout.addWidget(btn_delete)
                
                list_item = QListWidgetItem()
                item_widget.adjustSize()
                list_item.setSizeHint(QSize(0, 72))
                
                self.backup_list.addItem(list_item)
                self.backup_list.setItemWidget(list_item, item_widget)
                
        except Exception as e:
            print(f"Erreur chargement sauvegardes: {e}")
            item = QListWidgetItem(f"❌ Erreur: {str(e)}")
            item.setForeground(QColor("#EF4444"))
            self.backup_list.addItem(item)
    
    def delete_backup(self, backup_path):
        reply = MessageBox.question(  # ✅ Utilisation de MessageBox
            self,
            "🗑️ Supprimer",
            f"Supprimer la sauvegarde :\n📁 {backup_path.name}\n\n⚠️ Action irréversible."
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                shutil.rmtree(backup_path)
                self.set_status(f"🗑️ Supprimée : {backup_path.name}", "info")
                self.load_backups()
            except Exception as e:
                MessageBox.critical(  # ✅ Utilisation de MessageBox
                    self,
                    "❌ Erreur",
                    f"Erreur: {str(e)}"
                )