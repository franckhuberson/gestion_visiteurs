"""
Page des logs d'audit - SIGB-CI
Historique des actions des utilisateurs
"""
import sys
import os
from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QScrollArea, QLineEdit,
    QDateEdit, QCheckBox
)
from PySide6.QtCore import Qt, QTimer, QDate
from PySide6.QtGui import QColor

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db


class LogsPage(QWidget):
    """Page des logs d'audit"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.apply_styles()
        
        # Charger les logs
        QTimer.singleShot(100, self.load_logs)
    
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget#logsContainer {
                background: #F8FAFC;
                border-radius: 16px;
            }
            
            QFrame#header {
                background: white;
                border-bottom: 1px solid #E2E8F0;
                padding: 12px 24px;
            }
            
            QLabel#pageTitle {
                font-size: 20px;
                font-weight: 700;
                color: #0F172A;
            }
            
            QLabel#pageSubtitle {
                font-size: 13px;
                color: #64748B;
            }
            
            QLineEdit, QComboBox, QDateEdit {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 8px 14px;
                font-size: 13px;
                min-height: 36px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border-color: #4F46E5;
            }
            
            QComboBox::drop-down {
                border: none;
                width: 30px;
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
            QComboBox QAbstractItemView::item:hover { background: #F1F5F9; }
            QComboBox QAbstractItemView::item:selected {
                background: #EEF2FF;
                color: #4F46E5;
            }
            
            QPushButton#filterBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                min-height: 36px;
            }
            QPushButton#filterBtn:hover { background: #4338CA; }
            
            QPushButton#refreshBtn {
                background: #F1F5F9;
                color: #334155;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                min-height: 36px;
            }
            QPushButton#refreshBtn:hover { background: #E2E8F0; }
            
            QPushButton#clearBtn {
                background: #FEF2F2;
                color: #EF4444;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                min-height: 36px;
            }
            QPushButton#clearBtn:hover { background: #FEE2E2; }
            
            QTableWidget {
                background: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                gridline-color: #E2E8F0;
                alternate-background-color: #F8FAFC;
            }
            QTableWidget::item {
                padding: 8px 12px;
            }
            QHeaderView::section {
                background: #F8FAFC;
                padding: 10px 12px;
                border: none;
                border-bottom: 2px solid #E2E8F0;
                font-weight: 600;
                color: #64748B;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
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
            
            QScrollArea { border: none; background: transparent; }
            
            QLabel#countLabel {
                color: #64748B;
                font-size: 13px;
                font-weight: 500;
            }
        """)
    
    def setup_ui(self):
        """Configure l'interface"""
        self.setObjectName("logsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # En-tête
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        header_left = QVBoxLayout()
        header_left.setSpacing(2)
        
        title = QLabel("📜 Logs d'audit")
        title.setObjectName("pageTitle")
        header_left.addWidget(title)
        
        subtitle = QLabel("Historique des actions des utilisateurs")
        subtitle.setObjectName("pageSubtitle")
        header_left.addWidget(subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        main_layout.addWidget(header)
        
        # Zone de contenu
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 16, 24, 24)
        content_layout.setSpacing(16)
        
        # === FILTRES ===
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        
        # Recherche
        lbl_search = QLabel("🔍 Rechercher:")
        lbl_search.setStyleSheet("font-weight: 600; color: #334155; font-size: 13px;")
        filter_layout.addWidget(lbl_search)
        
        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText("Action, utilisateur, détails...")
        self.input_search.setMinimumWidth(200)
        filter_layout.addWidget(self.input_search)
        
        # Type d'action
        lbl_action = QLabel("Action:")
        lbl_action.setStyleSheet("font-weight: 600; color: #334155; font-size: 13px;")
        filter_layout.addWidget(lbl_action)
        
        self.combo_action = QComboBox()
        self.combo_action.addItems(["Toutes", "CONNEXION", "DECONNEXION", "CHANGEMENT_MDP", 
                                    "REINITIALISATION_MDP", "ACTIVATION_2FA", "DESACTIVATION_2FA"])
        self.combo_action.setMinimumWidth(150)
        filter_layout.addWidget(self.combo_action)
        
        # Date
        lbl_date = QLabel("Du:")
        lbl_date.setStyleSheet("font-weight: 600; color: #334155; font-size: 13px;")
        filter_layout.addWidget(lbl_date)
        
        self.date_debut = QDateEdit()
        self.date_debut.setCalendarPopup(True)
        self.date_debut.setDate(QDate.currentDate().addDays(-30))
        self.date_debut.setDisplayFormat("dd/MM/yyyy")
        filter_layout.addWidget(self.date_debut)
        
        lbl_date_fin = QLabel("Au:")
        lbl_date_fin.setStyleSheet("font-weight: 600; color: #334155; font-size: 13px;")
        filter_layout.addWidget(lbl_date_fin)
        
        self.date_fin = QDateEdit()
        self.date_fin.setCalendarPopup(True)
        self.date_fin.setDate(QDate.currentDate())
        self.date_fin.setDisplayFormat("dd/MM/yyyy")
        filter_layout.addWidget(self.date_fin)
        
        filter_layout.addStretch()
        
        btn_filter = QPushButton("🔍 Filtrer")
        btn_filter.setObjectName("filterBtn")
        btn_filter.clicked.connect(self.load_logs)
        filter_layout.addWidget(btn_filter)
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.setObjectName("refreshBtn")
        btn_refresh.clicked.connect(self.load_logs)
        filter_layout.addWidget(btn_refresh)
        
        content_layout.addLayout(filter_layout)
        
        # === TABLEAU ===
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(5)
        self.logs_table.setHorizontalHeaderLabels(["Date/Heure", "Utilisateur", "Action", "Détails", "IP"])
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.logs_table.setShowGrid(False)
        self.logs_table.verticalHeader().setVisible(False)
        self.logs_table.setAlternatingRowColors(True)
        self.logs_table.setMinimumHeight(400)
        content_layout.addWidget(self.logs_table)
        
        # === BAS DE PAGE ===
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 4, 0, 0)
        
        self.count_label = QLabel("0 entrées")
        self.count_label.setObjectName("countLabel")
        footer_layout.addWidget(self.count_label)
        
        footer_layout.addStretch()
        
        btn_clear = QPushButton("🗑️ Effacer les logs")
        btn_clear.setObjectName("clearBtn")
        btn_clear.clicked.connect(self.clear_logs)
        footer_layout.addWidget(btn_clear)
        
        content_layout.addLayout(footer_layout)
        
        main_layout.addWidget(content)
    
    def load_logs(self):
        """Charge les logs avec filtres"""
        try:
            # Récupérer les filtres
            search = self.input_search.text().strip()
            action_filter = self.combo_action.currentText()
            date_debut = self.date_debut.date().toString("yyyy-MM-dd")
            date_fin = self.date_fin.date().toString("yyyy-MM-dd")
            
            # Construire la requête
            query = """
                SELECT l.*, u.nom as utilisateur_nom
                FROM logs_audit l
                LEFT JOIN utilisateurs u ON l.utilisateur_id = u.id
                WHERE 1=1
            """
            params = []
            
            if action_filter != "Toutes":
                query += " AND l.action = %s"
                params.append(action_filter)
            
            if search:
                query += """ AND (
                    l.action ILIKE %s OR 
                    l.details ILIKE %s OR 
                    u.nom ILIKE %s OR
                    l.ip_adresse ILIKE %s
                )"""
                search_param = f"%{search}%"
                params.extend([search_param, search_param, search_param, search_param])
            
            if date_debut and date_fin:
                query += " AND DATE(l.date_action) BETWEEN %s AND %s"
                params.extend([date_debut, date_fin])
            
            query += " ORDER BY l.date_action DESC LIMIT 500"
            
            logs = db.execute_query(query, tuple(params) if params else None)
            
            # Afficher les logs
            self.logs_table.setRowCount(len(logs) if logs else 0)
            
            if logs:
                for row, log in enumerate(logs):
                    # Date
                    date_str = log['date_action'].strftime("%d/%m/%Y %H:%M:%S") if log['date_action'] else '-'
                    self.logs_table.setItem(row, 0, QTableWidgetItem(date_str))
                    
                    # Utilisateur
                    self.logs_table.setItem(row, 1, QTableWidgetItem(log['utilisateur_nom'] or 'Système'))
                    
                    # Action avec couleur
                    action_item = QTableWidgetItem(log['action'])
                    colors = {
                        'CONNEXION': '#10B981',
                        'DECONNEXION': '#64748B',
                        'CHANGEMENT_MDP': '#3B82F6',
                        'REINITIALISATION_MDP': '#F59E0B',
                        'ACTIVATION_2FA': '#8B5CF6',
                        'DESACTIVATION_2FA': '#EF4444'
                    }
                    action_item.setForeground(QColor(colors.get(log['action'], '#64748B')))
                    self.logs_table.setItem(row, 2, action_item)
                    
                    # Détails
                    self.logs_table.setItem(row, 3, QTableWidgetItem(log['details'] or '-'))
                    
                    # IP
                    self.logs_table.setItem(row, 4, QTableWidgetItem(log['ip_adresse'] or '-'))
            
            # Mettre à jour le compteur
            count = len(logs) if logs else 0
            self.count_label.setText(f"{count} entrées")
            
        except Exception as e:
            print(f"Erreur chargement logs: {e}")
            self.count_label.setText("Erreur de chargement")
    
    def clear_logs(self):
        """Efface tous les logs (avec confirmation)"""
        reply = QMessageBox.question(
            self,
            "🗑️ Effacer les logs",
            "Êtes-vous sûr de vouloir effacer TOUS les logs d'audit ?\n\n"
            "⚠️ Cette action est irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                db.execute_query("DELETE FROM logs_audit")
                QMessageBox.information(
                    self,
                    "✅ Succès",
                    "Tous les logs ont été effacés avec succès.",
                    QMessageBox.StandardButton.Ok
                )
                self.load_logs()
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    f"Erreur lors de l'effacement des logs: {str(e)}",
                    QMessageBox.StandardButton.Ok
                )