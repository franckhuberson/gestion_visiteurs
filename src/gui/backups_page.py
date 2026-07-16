"""
Page Sauvegardes - Version ultra simplifiée et rapide
SIGB-CI Gestion des Clients
"""
import os
import sys
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QMessageBox,
    QScrollArea, QGroupBox, QListWidget, QListWidgetItem,
    QProgressBar
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QDesktopServices
from PySide6.QtCore import QUrl

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.backup.backup_manager import backup_manager


class BackupsPage(QWidget):
    """Page Sauvegardes - Version ultra simplifiée"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        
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
                height: 6px;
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
        
        subtitle = QLabel("Gestion des sauvegardes")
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
        
        self.btn_backup = QPushButton("📦 Nouvelle sauvegarde")
        self.btn_backup.setObjectName("backupBtn")
        self.btn_backup.clicked.connect(self.do_backup)
        actions_layout.addWidget(self.btn_backup)
        
        self.btn_view = QPushButton("📂 Ouvrir le dossier")
        self.btn_view.setObjectName("viewBtn")
        self.btn_view.clicked.connect(self.open_backup_folder)
        actions_layout.addWidget(self.btn_view)
        
        actions_layout.addStretch()
        scroll_layout.addWidget(group_actions)
        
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
    
    def do_backup(self):
        reply = QMessageBox.question(
            self,
            "📦 Sauvegarde",
            "Voulez-vous effectuer une sauvegarde de la base de données ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        self.btn_backup.setEnabled(False)
        self.btn_backup.setText("⏳ Sauvegarde...")
        self.set_status("⏳ Sauvegarde en cours...", "info")
        
        try:
            result = backup_manager.create_backup(backup_type='quotidienne', upload_cloud=False)
            
            if result.get('success', False):
                self.set_status("✅ Sauvegarde réussie !", "success")
                QMessageBox.information(
                    self,
                    "✅ Succès",
                    f"Sauvegarde créée avec succès !",
                    QMessageBox.StandardButton.Ok
                )
                self.load_backups()
            else:
                error_msg = result.get('message', 'Erreur inconnue')
                self.set_status(f"❌ Erreur: {error_msg}", "error")
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    f"Erreur: {error_msg}",
                    QMessageBox.StandardButton.Ok
                )
                
        except Exception as e:
            self.set_status(f"❌ Erreur: {str(e)}", "error")
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur: {str(e)}",
                QMessageBox.StandardButton.Ok
            )
        finally:
            self.btn_backup.setEnabled(True)
            self.btn_backup.setText("📦 Nouvelle sauvegarde")
    
    def open_backup_folder(self):
        try:
            backup_dir = backup_manager.backup_dir
            if backup_dir and os.path.exists(backup_dir):
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(backup_dir)))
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
            backups = backup_manager.get_backups(limit=50)
            
            if not backups:
                item = QListWidgetItem("📭 Aucune sauvegarde disponible")
                item.setForeground(QColor("#94A3B8"))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.backup_list.addItem(item)
                return
            
            for backup in backups:
                filename = backup.get('nom_fichier', '').replace('.zip', '').replace('.sql', '')
                
                size = backup.get('taille_bytes', 0)
                if size > 1024 * 1024:
                    size_str = f"{size / 1024 / 1024:.1f} MB"
                elif size > 1024:
                    size_str = f"{size / 1024:.1f} KB"
                else:
                    size_str = f"{size} B"
                
                date_creation = backup.get('date_creation')
                if date_creation:
                    date_str = date_creation.strftime("%d/%m/%Y %H:%M")
                else:
                    date_str = "-"
                
                item_widget = QWidget()
                item_layout = QHBoxLayout(item_widget)
                item_layout.setContentsMargins(8, 4, 8, 4)
                item_layout.setSpacing(12)
                
                info_layout = QVBoxLayout()
                info_layout.setSpacing(2)
                
                name_label = QLabel(f"📄 {filename}")
                name_label.setStyleSheet("font-weight: 600; color: #0F172A; font-size: 14px;")
                info_layout.addWidget(name_label)
                
                detail_label = QLabel(f"📅 {date_str}  •  📦 {size_str}")
                detail_label.setStyleSheet("color: #64748B; font-size: 12px;")
                info_layout.addWidget(detail_label)
                
                item_layout.addLayout(info_layout)
                item_layout.addStretch()
                
                btn_delete = QPushButton("🗑️ Supprimer")
                btn_delete.setObjectName("deleteBtn")
                btn_delete.clicked.connect(lambda checked, b=backup: self.delete_backup(b))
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
    
    def delete_backup(self, backup):
        filename = backup.get('nom_fichier', '').replace('.zip', '').replace('.sql', '')
        
        reply = QMessageBox.question(
            self,
            "🗑️ Supprimer",
            f"Supprimer la sauvegarde :\n📄 {filename}\n\n⚠️ Action irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                backup_id = backup.get('id')
                if backup_id:
                    result = backup_manager.delete_backup(backup_id)
                    if result:
                        self.set_status(f"🗑️ Supprimée : {filename}", "info")
                        self.load_backups()
                    else:
                        QMessageBox.critical(
                            self,
                            "❌ Erreur",
                            "Erreur lors de la suppression.",
                            QMessageBox.StandardButton.Ok
                        )
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    f"Erreur: {str(e)}",
                    QMessageBox.StandardButton.Ok
                )