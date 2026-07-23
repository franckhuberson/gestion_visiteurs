"""
Page Dashboard - Tableau de bord
SIGB-CI
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QHBoxLayout,
    QLabel, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from ...database.connexion import db


class DashboardPage(QWidget):
    """Page Tableau de bord"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.stat_cards = []
        
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(16)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(16)
        
        stats_grid = QGridLayout()
        stats_grid.setSpacing(12)
        
        self.stat_cards = []
        stats = [
            ("👥", "Clients", "0", "#4F46E5"),
            ("📋", "Demandes", "0", "#7C3AED"),
            ("⏳", "En attente", "0", "#F59E0B"),
            ("✅", "Traités", "0", "#10B981")
        ]
        
        for i, (icon, label, value, color) in enumerate(stats):
            card = QFrame()
            card.setObjectName("statCard")
            card.setStyleSheet("""
                QFrame#statCard {
                    background: white;
                    border-radius: 14px;
                    border: 1px solid #E2E8F0;
                    min-height: 80px;
                }
            """)
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(16, 12, 16, 12)
            card_layout.setSpacing(12)
            
            icon_label = QLabel(icon)
            icon_label.setStyleSheet(f"background: {color}15; padding: 10px; border-radius: 10px; font-size: 20px;")
            card_layout.addWidget(icon_label)
            
            text_layout = QVBoxLayout()
            text_layout.setSpacing(0)
            
            value_label = QLabel(value)
            value_label.setStyleSheet("font-size: 24px; font-weight: 700; color: #0F172A;")
            text_layout.addWidget(value_label)
            
            label_label = QLabel(label)
            label_label.setStyleSheet("font-size: 12px; color: #64748B;")
            text_layout.addWidget(label_label)
            
            card_layout.addLayout(text_layout)
            card_layout.addStretch()
            
            self.stat_cards.append((card, value_label))
            stats_grid.addWidget(card, i // 2, i % 2)
        
        scroll_layout.addLayout(stats_grid)
        
        table_label = QLabel("📋 Dernières demandes")
        table_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #0F172A;")
        scroll_layout.addWidget(table_label)
        
        self.dashboard_table = QTableWidget()
        self.dashboard_table.setColumnCount(4)
        self.dashboard_table.setHorizontalHeaderLabels(["Client", "Type", "Statut", "Date"])
        self.dashboard_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dashboard_table.setShowGrid(False)
        self.dashboard_table.verticalHeader().setVisible(False)
        self.dashboard_table.setMinimumHeight(200)
        self.dashboard_table.setStyleSheet("""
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
        scroll_layout.addWidget(self.dashboard_table)
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
    
    def load_data(self):
        try:
            result = db.execute_one("SELECT COUNT(*) FROM visiteurs")
            clients = result['count'] if result else 0
            
            result = db.execute_one("SELECT COUNT(*) FROM demandes")
            demandes = result['count'] if result else 0
            
            result = db.execute_one("SELECT COUNT(*) FROM demandes WHERE statut = 'en_attente'")
            attente = result['count'] if result else 0
            
            result = db.execute_one("SELECT COUNT(*) FROM demandes WHERE statut IN ('traite', 'cloture')")
            traites = result['count'] if result else 0
            
            values = [clients, demandes, attente, traites]
            for i, (card, label) in enumerate(self.stat_cards):
                label.setText(str(values[i]))
            
            demandes_list = db.execute_query("""
                SELECT v.nom, v.prenom, d.type_demande, d.statut, d.date_creation
                FROM demandes d
                JOIN visiteurs v ON d.visiteur_id = v.id
                ORDER BY d.date_creation DESC
                LIMIT 10
            """)
            
            self.dashboard_table.setRowCount(len(demandes_list) if demandes_list else 0)
            if demandes_list:
                for row, d in enumerate(demandes_list):
                    self.dashboard_table.setItem(row, 0, QTableWidgetItem(f"{d['prenom']} {d['nom']}"))
                    self.dashboard_table.setItem(row, 1, QTableWidgetItem(d['type_demande']))
                    
                    statut_item = QTableWidgetItem(d['statut'])
                    colors = {
                        'en_attente': '#F59E0B',
                        'en_cours': '#3B82F6',
                        'traite': '#10B981',
                        'cloture': '#64748B'
                    }
                    statut_item.setForeground(QColor(colors.get(d['statut'], '#64748B')))
                    self.dashboard_table.setItem(row, 2, statut_item)
                    
                    self.dashboard_table.setItem(row, 3, QTableWidgetItem(
                        d['date_creation'].strftime("%d/%m/%Y") if d['date_creation'] else ""
                    ))
        except Exception as e:
            print(f"Erreur dashboard: {e}")