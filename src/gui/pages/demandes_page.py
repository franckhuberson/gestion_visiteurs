"""
Page Demandes - Gestion des demandes
SIGB-CI
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QMessageBox,
    QComboBox, QLabel, QDialog, QTextEdit,
    QFileDialog
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from datetime import datetime
from pathlib import Path

from ...database.connexion import db
from ..widgets.demande_form import DemandeForm
from ...utils.exporter import exporter


class DemandesPage(QWidget):
    
    demande_saved = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.demande_form = None
        self.demande_stack = None
        self.demande_form_container = None
        
        self.photos_dir = Path(__file__).parent.parent.parent.parent / 'data' / 'photos'
        
        self.setup_ui()
        self.load_demandes()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.demande_stack = QStackedWidget()
        
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 16, 0, 16)
        list_layout.setSpacing(12)
        
        actions = QHBoxLayout()
        actions.setSpacing(10)
        
        btn_new = QPushButton("➕ Nouvelle demande")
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
        btn_new.clicked.connect(self.show_add_demande_form)
        actions.addWidget(btn_new)
        
        actions.addStretch()
        
        lbl_filter = QLabel("Filtrer:")
        lbl_filter.setStyleSheet("font-weight: 600; color: #334155;")
        actions.addWidget(lbl_filter)
        
        self.combo_filter = QComboBox()
        self.combo_filter.addItems(["Tous", "En attente", "En cours", "Traité", "Annulé"])
        self.combo_filter.currentTextChanged.connect(self.load_demandes)
        actions.addWidget(self.combo_filter)
        
        btn_export_excel = QPushButton("📊 Excel")
        btn_export_excel.setObjectName("exportBtn")
        btn_export_excel.setStyleSheet("""
            QPushButton#exportBtn {
                background: #10B981;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: 600;
                font-size: 12px;
                min-height: 32px;
            }
            QPushButton#exportBtn:hover { background: #059669; }
        """)
        btn_export_excel.clicked.connect(self.export_excel)
        actions.addWidget(btn_export_excel)
        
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
        btn_refresh.clicked.connect(self.load_demandes)
        actions.addWidget(btn_refresh)
        
        list_layout.addLayout(actions)
        
        self.demandes_table = QTableWidget()
        self.demandes_table.setColumnCount(5)
        self.demandes_table.setHorizontalHeaderLabels(["Client", "Type", "Statut", "Date", "Actions"])
        self.demandes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.demandes_table.setShowGrid(False)
        self.demandes_table.verticalHeader().setVisible(False)
        self.demandes_table.setAlternatingRowColors(True)
        self.demandes_table.setMinimumHeight(300)
        self.demandes_table.setStyleSheet("""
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
        list_layout.addWidget(self.demandes_table)
        
        self.demande_form_container = QWidget()
        self.demande_form_container.setObjectName("formContainer")
        self.demande_form_container.setStyleSheet("background: #F8FAFC; border-radius: 12px;")
        form_layout = QVBoxLayout(self.demande_form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(0)
        self.demande_form_container.hide()
        
        self.demande_stack.addWidget(list_widget)
        self.demande_stack.addWidget(self.demande_form_container)
        
        layout.addWidget(self.demande_stack)
    
    def load_demandes(self):
        try:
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
            
            statut_colors = {
                'en_attente': '#F59E0B',
                'en_cours': '#3B82F6',
                'traite': '#10B981',
                'annule': '#64748B'
            }
            
            statut_labels = {
                'en_attente': '⏳ En attente',
                'en_cours': '🔄 En cours',
                'traite': '✅ Traité',
                'annule': '❌ Annulé'
            }
            
            self.demandes_table.setRowCount(len(demandes) if demandes else 0)
            if demandes:
                for row, d in enumerate(demandes):
                    self.demandes_table.setItem(row, 0, QTableWidgetItem(f"{d['client_prenom']} {d['client_nom']}"))
                    self.demandes_table.setItem(row, 1, QTableWidgetItem(d['type_demande']))
                    
                    statut_item = QTableWidgetItem(statut_labels.get(d['statut'], d['statut']))
                    statut_item.setForeground(QColor(statut_colors.get(d['statut'], '#64748B')))
                    self.demandes_table.setItem(row, 2, statut_item)
                    
                    self.demandes_table.setItem(row, 3, QTableWidgetItem(
                        d['date_creation'].strftime("%d/%m/%Y") if d['date_creation'] else ""
                    ))
                    
                    action_widget = QWidget()
                    action_layout = QHBoxLayout(action_widget)
                    action_layout.setContentsMargins(0, 0, 0, 0)
                    action_layout.setSpacing(4)
                    
                    btn_status = QPushButton("📌 Statut")
                    btn_status.setStyleSheet("""
                        QPushButton {
                            background: #4F46E5;
                            color: white;
                            border: none;
                            border-radius: 6px;
                            padding: 4px 12px;
                            font-size: 12px;
                            min-height: 28px;
                        }
                        QPushButton:hover { background: #4338CA; }
                    """)
                    btn_status.clicked.connect(lambda checked, d=d: self.change_statut(d))
                    
                    btn_edit = QPushButton("✏️")
                    btn_edit.setStyleSheet("""
                        QPushButton {
                            background: #4F46E5;
                            color: white;
                            border: none;
                            border-radius: 6px;
                            padding: 4px 12px;
                            font-size: 12px;
                            min-height: 28px;
                        }
                        QPushButton:hover { background: #4338CA; }
                    """)
                    btn_edit.setFixedWidth(30)
                    btn_edit.clicked.connect(lambda checked, d=d: self.show_edit_demande_form(d))
                    
                    btn_delete = QPushButton("🗑️")
                    btn_delete.setStyleSheet("""
                        QPushButton {
                            background: #EF4444;
                            color: white;
                            border: none;
                            border-radius: 6px;
                            padding: 4px 12px;
                            font-size: 12px;
                            min-height: 28px;
                        }
                        QPushButton:hover { background: #DC2626; }
                    """)
                    btn_delete.setFixedWidth(30)
                    btn_delete.clicked.connect(lambda checked, d=d: self.delete_demande(d))
                    
                    action_layout.addWidget(btn_status)
                    action_layout.addWidget(btn_edit)
                    action_layout.addWidget(btn_delete)
                    action_layout.addStretch()
                    
                    self.demandes_table.setCellWidget(row, 4, action_widget)
                    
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
                self.demande_form_container.layout().removeWidget(self.demande_form)
            self.demande_form.deleteLater()
            self.demande_form = None
        
        self.demande_form = DemandeForm(self, demande_data, client_id)
        self.demande_form.back_to_list.connect(self.hide_demande_form)
        self.demande_form.demande_saved.connect(self.on_demande_saved)
        
        if self.demande_form_container.layout():
            self.demande_form_container.layout().addWidget(self.demande_form)
        
        self.demande_form_container.show()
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
        dialog.setMinimumSize(400, 250)
        dialog.setModal(True)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(10)
        
        current_status = demande['statut']
        status_labels = {
            'en_attente': '⏳ En attente',
            'en_cours': '🔄 En cours',
            'traite': '✅ Traité',
            'annule': '❌ Annulé',
        }
        
        lbl_current = QLabel(f"Statut actuel: {status_labels.get(current_status, current_status)}")
        lbl_current.setStyleSheet("font-weight: 600;")
        layout.addWidget(lbl_current)
        
        lbl_new = QLabel("Nouveau statut:")
        layout.addWidget(lbl_new)
        
        combo_status = QComboBox()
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
        layout.addWidget(lbl_comment)
        
        input_comment = QTextEdit()
        input_comment.setPlaceholderText("Ajoutez un commentaire sur ce changement...")
        input_comment.setMaximumHeight(60)
        layout.addWidget(input_comment)
        
        btn_layout = QHBoxLayout()
        btn_cancel = QPushButton("Annuler")
        btn_cancel.clicked.connect(dialog.reject)
        
        btn_save = QPushButton("✅ Valider")
        btn_save.setStyleSheet("background: #4F46E5; color: white; padding: 8px 20px; border-radius: 8px;")
        btn_save.clicked.connect(lambda: self._update_status(dialog, demande, combo_status, input_comment))
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addStretch()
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
            
            QMessageBox.information(dialog, "✅ Succès", "Statut mis à jour !", QMessageBox.StandardButton.Ok)
            dialog.accept()
            self.load_demandes()
            if self.parent_window:
                self.parent_window.load_dashboard()
            
        except Exception as e:
            QMessageBox.critical(dialog, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def delete_demande(self, demande):
        reply = QMessageBox.question(
            self,
            "🗑️ Supprimer la demande",
            f"Êtes-vous sûr de vouloir supprimer cette demande ?\n⚠️ Action irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                db.execute_query("DELETE FROM demandes WHERE id = %s", (demande['id'],))
                QMessageBox.information(self, "✅ Succès", "Demande supprimée.", QMessageBox.StandardButton.Ok)
                self.load_demandes()
                if self.parent_window:
                    self.parent_window.load_dashboard()
            except Exception as e:
                QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def get_piece_files(self, client_id):
        piece_files = []
        if client_id:
            for file in self.photos_dir.glob(f"client_{client_id}_recto.*"):
                piece_files.append(file.name)
            for file in self.photos_dir.glob(f"client_{client_id}_verso.*"):
                piece_files.append(file.name)
        return ', '.join(piece_files) if piece_files else 'Aucune'
    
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
                piece_files = self.get_piece_files(d['visiteur_id'])
                
                result.append({
                    'Client': f"{d['client_prenom']} {d['client_nom']}",
                    'Email': d['client_email'] or '',
                    'Téléphone': d['client_telephone'] or '',
                    'Profession': d['client_profession'] or '',
                    'Pièce d\'identité': piece_files,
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
                QMessageBox.warning(
                    self,
                    "⚠️ Aucune donnée",
                    "Aucune demande à exporter.",
                    QMessageBox.StandardButton.Ok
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
            
            QMessageBox.information(
                self,
                "✅ Export réussi",
                f"Le fichier Excel a été exporté :\n{filename}",
                QMessageBox.StandardButton.Ok
            )
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de l'export Excel :\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )