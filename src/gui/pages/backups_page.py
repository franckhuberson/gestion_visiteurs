"""
Page Sauvegardes - Gestion des sauvegardes
SIGB-CI Gestion des Clients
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
    QProgressBar, QFileDialog, QApplication
)
from PySide6.QtCore import Qt, QTimer, QEventLoop
from PySide6.QtGui import QColor, QDesktopServices
from PySide6.QtCore import QUrl

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.utils.exporter import exporter
from src.backup.backup_manager import backup_manager
from src.backup.cloud_storage import cloud_storage


class BackupsPage(QWidget):
    """Page Sauvegardes"""
    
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
        
        self.setup_ui()
        self.apply_styles()
        self.load_backups()
    
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget#backupsContainer {
                background: #F8FAFC;
                border-radius: 16px;
            }
            
            QLabel#sectionTitle {
                font-size: 22px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#sectionSubtitle {
                font-size: 14px;
                color: #64748B;
            }
            
            QGroupBox {
                font-weight: 600;
                color: #0F172A;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding-top: 16px;
                margin-top: 8px;
                background: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 10px;
                background: #FFFFFF;
            }
            
            QPushButton#backupBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px 32px;
                font-size: 16px;
                font-weight: 700;
                min-height: 56px;
            }
            QPushButton#backupBtn:hover {
                background: #4338CA;
            }
            QPushButton#backupBtn:disabled {
                background: #94A3B8;
            }
            
            QPushButton#cloudBtn {
                background: #F59E0B;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px 32px;
                font-size: 16px;
                font-weight: 700;
                min-height: 56px;
            }
            QPushButton#cloudBtn:hover {
                background: #D97706;
            }
            QPushButton#cloudBtn:disabled {
                background: #94A3B8;
            }
            
            QPushButton#viewBtn {
                background: #10B981;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 16px 32px;
                font-size: 16px;
                font-weight: 700;
                min-height: 56px;
            }
            QPushButton#viewBtn:hover {
                background: #059669;
            }
            
            QPushButton#deleteBtn {
                background: #EF4444;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 6px 16px;
                font-size: 13px;
                font-weight: 600;
                min-height: 34px;
            }
            QPushButton#deleteBtn:hover {
                background: #DC2626;
            }
            
            QListWidget {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                padding: 8px;
                min-height: 200px;
            }
            QListWidget::item {
                padding: 12px 16px;
                border-radius: 8px;
                border-bottom: 1px solid #F1F5F9;
            }
            QListWidget::item:hover {
                background: #F1F5F9;
            }
            QListWidget::item:selected {
                background: #EEF2FF;
            }
            
            QProgressBar {
                border: none;
                border-radius: 8px;
                background: #F1F5F9;
                height: 10px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: #4F46E5;
                border-radius: 8px;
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
            
            QFrame#statusFrame {
                background: #F1F5F9;
                border-radius: 10px;
                padding: 10px 16px;
                margin-top: 8px;
            }
            QLabel#statusLabel {
                font-size: 13px;
                font-weight: 500;
            }
            QLabel#statusLabel[status="success"] {
                color: #10B981;
            }
            QLabel#statusLabel[status="error"] {
                color: #EF4444;
            }
            QLabel#statusLabel[status="info"] {
                color: #F59E0B;
            }
            
            QFrame#progressContainer {
                background: white;
                border-radius: 10px;
                padding: 16px;
                margin-top: 8px;
                border: 1px solid #E2E8F0;
            }
            QLabel#progressLabel {
                font-size: 13px;
                color: #334155;
            }
        """)
    
    def setup_ui(self):
        self.setObjectName("backupsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header = QFrame()
        header.setStyleSheet("background: white; border-bottom: 1px solid #E2E8F0; padding: 16px 24px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        header_left = QVBoxLayout()
        header_left.setSpacing(2)
        
        title = QLabel("💾 Sauvegardes")
        title.setObjectName("sectionTitle")
        header_left.addWidget(title)
        
        subtitle = QLabel("Export des demandes et des pièces scannées")
        subtitle.setObjectName("sectionSubtitle")
        header_left.addWidget(subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        main_layout.addWidget(header)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: transparent;")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(16)
        scroll_layout.setContentsMargins(30, 20, 30, 30)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        group_actions = QGroupBox("📦 Actions")
        actions_layout = QHBoxLayout(group_actions)
        actions_layout.setContentsMargins(20, 16, 20, 20)
        actions_layout.setSpacing(16)
        
        self.btn_backup = QPushButton("📦 Exporter en local")
        self.btn_backup.setObjectName("backupBtn")
        self.btn_backup.clicked.connect(self.do_backup)
        actions_layout.addWidget(self.btn_backup)
        
        self.btn_cloud = QPushButton("☁️ Exporter vers le cloud")
        self.btn_cloud.setObjectName("cloudBtn")
        self.btn_cloud.clicked.connect(self.do_cloud_backup)
        actions_layout.addWidget(self.btn_cloud)
        
        self.btn_view = QPushButton("📂 Ouvrir le dossier")
        self.btn_view.setObjectName("viewBtn")
        self.btn_view.clicked.connect(self.open_backup_folder)
        actions_layout.addWidget(self.btn_view)
        
        actions_layout.addStretch()
        scroll_layout.addWidget(group_actions)
        
        self.progress_container = QFrame()
        self.progress_container.setObjectName("progressContainer")
        progress_layout = QVBoxLayout(self.progress_container)
        progress_layout.setSpacing(8)
        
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
        
        group_list = QGroupBox("📋 Sauvegardes existantes")
        list_layout = QVBoxLayout(group_list)
        list_layout.setContentsMargins(16, 12, 16, 16)
        list_layout.setSpacing(8)
        
        self.backup_list = QListWidget()
        self.backup_list.setMinimumHeight(200)
        list_layout.addWidget(self.backup_list)
        
        status_frame = QFrame()
        status_frame.setObjectName("statusFrame")
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(0, 0, 0, 0)
        
        self.status_label = QLabel("✅ Prêt")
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
        
        reply = QMessageBox.question(
            self,
            "📦 Sauvegarde locale",
            "Voulez-vous exporter toutes les demandes et les pièces scannées en local ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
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
                QMessageBox.warning(
                    self,
                    "⚠️ Aucune donnée",
                    "Aucune demande à exporter.",
                    QMessageBox.StandardButton.Ok
                )
                self.is_backup_running = False
                self.btn_backup.setEnabled(True)
                self.btn_backup.setText("📦 Exporter en local")
                if self.progress_container:
                    self.progress_container.setVisible(False)
                self.set_status("✅ Prêt", "success")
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
                for row in demandes_with_photos:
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
            
            QMessageBox.information(
                self,
                "✅ Succès",
                f"Sauvegarde locale terminée avec succès !\n\n"
                f"📊 Demandes exportées: {len(data)}\n"
                f"📸 Photos copiées: {photos_copied}\n"
                f"📁 Dossier: {backup_folder}",
                QMessageBox.StandardButton.Ok
            )
            
            self.load_backups()
            if self.progress_container:
                self.progress_container.setVisible(False)
            
        except Exception as e:
            self.set_status(f"❌ Erreur: {str(e)}", "error")
            self.update_progress(100, f"❌ Erreur: {str(e)}")
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de la sauvegarde:\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )
        finally:
            self.is_backup_running = False
            self.btn_backup.setEnabled(True)
            self.btn_backup.setText("📦 Exporter en local")
    
    def do_cloud_backup(self):
        if self.is_cloud_backup_running:
            return
        
        reply = QMessageBox.question(
            self,
            "☁️ Sauvegarde vers le cloud",
            "Voulez-vous exporter la base de données et les photos vers Google Drive ?\n\n"
            "La sauvegarde sera compressée et uploadée.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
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
            # Étape 1: Sauvegarde de la base de données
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
            
            # Copier la sauvegarde DB dans le dossier temporaire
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
                
                QMessageBox.information(
                    self,
                    "✅ Succès",
                    f"Sauvegarde vers le cloud terminée avec succès !\n\n"
                    f"📊 Demandes exportées: {len(data) if data else 0}\n"
                    f"📸 Photos copiées: {photos_copied}\n"
                    f"📁 Fichier: {zip_filename.name}\n"
                    f"☁️ Google Drive: {cloud_result.get('link', 'Vérifiez votre Drive')}",
                    QMessageBox.StandardButton.Ok
                )
            else:
                raise Exception(cloud_result.get('message', 'Erreur lors de l\'upload'))
            
            shutil.rmtree(temp_dir)
            
            if self.progress_container:
                self.progress_container.setVisible(False)
            
        except Exception as e:
            self.set_status(f"❌ Erreur: {str(e)}", "error")
            self.update_progress(100, f"❌ Erreur: {str(e)}")
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de la sauvegarde cloud:\n{str(e)}",
                QMessageBox.StandardButton.Ok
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
                QMessageBox.warning(
                    self,
                    "⚠️ Dossier introuvable",
                    "Le dossier des sauvegardes n'existe pas.",
                    QMessageBox.StandardButton.Ok
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur: {str(e)}",
                QMessageBox.StandardButton.Ok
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
                item_widget = QWidget()
                item_layout = QHBoxLayout(item_widget)
                item_layout.setContentsMargins(8, 4, 8, 4)
                item_layout.setSpacing(12)
                
                info_layout = QVBoxLayout()
                info_layout.setSpacing(2)
                
                name_label = QLabel(f"📁 {backup['name']}")
                name_label.setStyleSheet("font-weight: 600; color: #0F172A; font-size: 14px;")
                info_layout.addWidget(name_label)
                
                detail_label = QLabel(f"📅 {backup['date']}  •  📊 {backup['demandes']} demandes  •  📸 {backup['photos']} photos")
                detail_label.setStyleSheet("color: #64748B; font-size: 12px;")
                info_layout.addWidget(detail_label)
                
                item_layout.addLayout(info_layout)
                item_layout.addStretch()
                
                btn_delete = QPushButton("🗑️ Supprimer")
                btn_delete.setObjectName("deleteBtn")
                btn_delete.clicked.connect(lambda checked, p=backup['path']: self.delete_backup(p))
                item_layout.addWidget(btn_delete)
                
                list_item = QListWidgetItem()
                list_item.setSizeHint(item_widget.sizeHint())
                
                self.backup_list.addItem(list_item)
                self.backup_list.setItemWidget(list_item, item_widget)
                
        except Exception as e:
            print(f"Erreur chargement sauvegardes: {e}")
            item = QListWidgetItem(f"❌ Erreur: {str(e)}")
            item.setForeground(QColor("#EF4444"))
            self.backup_list.addItem(item)
    
    def delete_backup(self, backup_path):
        reply = QMessageBox.question(
            self,
            "🗑️ Supprimer",
            f"Supprimer la sauvegarde :\n📁 {backup_path.name}\n\n⚠️ Action irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                shutil.rmtree(backup_path)
                self.set_status(f"🗑️ Supprimée : {backup_path.name}", "info")
                self.load_backups()
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    f"Erreur: {str(e)}",
                    QMessageBox.StandardButton.Ok
                )