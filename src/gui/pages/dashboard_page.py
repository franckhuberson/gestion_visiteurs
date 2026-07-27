"""
Page Dashboard - Tableau de bord
SIGB-CI - Design uniforme avec les couleurs de main_window
"""
import sys
import os
from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QHBoxLayout,
    QLabel, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

# Ajout du chemin du projet
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

try:
    from src.database.connexion import db
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    print("[WARN] Base de donnees non disponible, utilisation de donnees d'exemple")

# Icônes professionnelles
try:
    import qtawesome as qta
    HAS_QT_AWESOME = True
except ImportError:
    HAS_QT_AWESOME = False


class DashboardPage(QWidget):
    """Page Tableau de bord - Couleurs uniformisées"""
    
    # Couleurs harmonisées avec main_window
    COLORS = {
        'primary': '#4F46E5',      # Bleu principal
        'primary_dark': '#4338CA', # Bleu foncé
        'primary_light': '#EEF2FF', # Bleu clair
        'secondary': '#7C3AED',    # Violet
        'warning': '#F59E0B',      # Orange
        'success': '#10B981',      # Vert
        'text': '#0F172A',         # Texte principal
        'text_secondary': '#64748B', # Texte secondaire
        'border': '#E8ECF1',       # Bordure
        'bg': '#F8FAFC',           # Fond
        'white': '#FFFFFF',        # Blanc
    }
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.stat_cards = []
        self.value_labels = []
        
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(20)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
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
        """)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet(f"""
            background: {self.COLORS['bg']};
            border-radius: 16px;
        """)
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(20, 20, 20, 20)
        scroll_layout.setSpacing(24)
        
        # === STATISTIQUES - TOUTES SUR UNE LIGNE ===
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(12)
        
        self.stat_cards = []
        self.value_labels = []
        
        stats = [
            ("fa5s.users", "Clients", "0", self.COLORS['primary']),
            ("fa5s.clipboard-list", "Demandes", "0", self.COLORS['secondary']),
            ("fa5s.clock", "En attente", "0", self.COLORS['warning']),
            ("fa5s.check-circle", "Traités", "0", self.COLORS['success'])
        ]
        
        for i, (icon_code, label, value, color) in enumerate(stats):
            card = QFrame()
            card.setObjectName("statCard")
            card.setStyleSheet(f"""
                QFrame#statCard {{
                    background: {self.COLORS['white']};
                    border-radius: 12px;
                    border: 1px solid {self.COLORS['border']};
                    min-height: 80px;
                    max-height: 80px;
                }}
                QFrame#statCard:hover {{
                    border-color: {color};
                    background: #FAFBFC;
                }}
            """)
            
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(16, 12, 16, 12)
            card_layout.setSpacing(12)
            
            # Icône avec fond coloré
            icon_container = QFrame()
            icon_container.setFixedSize(40, 40)
            icon_container.setStyleSheet(f"""
                background: {color}12;
                border-radius: 10px;
            """)
            icon_container_layout = QVBoxLayout(icon_container)
            icon_container_layout.setAlignment(Qt.AlignCenter)
            
            if HAS_QT_AWESOME:
                icon = qta.icon(icon_code, color=color)
                icon_label = QLabel()
                icon_label.setPixmap(icon.pixmap(18, 18))
            else:
                icon_label = QLabel("◆")
                icon_label.setStyleSheet(f"font-size: 18px; color: {color};")
            
            icon_container_layout.addWidget(icon_label)
            card_layout.addWidget(icon_container)
            
            # Texte
            text_layout = QVBoxLayout()
            text_layout.setSpacing(0)
            
            value_label = QLabel(value)
            value_label.setStyleSheet(f"""
                font-size: 22px;
                font-weight: 700;
                color: {self.COLORS['text']};
                letter-spacing: -0.3px;
                background: transparent;
            """)
            text_layout.addWidget(value_label)
            
            label_label = QLabel(label)
            label_label.setStyleSheet(f"""
                font-size: 12px;
                color: {self.COLORS['text_secondary']};
                font-weight: 500;
                background: transparent;
            """)
            text_layout.addWidget(label_label)
            
            card_layout.addLayout(text_layout)
            card_layout.addStretch()
            
            self.stat_cards.append(card)
            self.value_labels.append(value_label)
            stats_layout.addWidget(card)
        
        scroll_layout.addLayout(stats_layout)
        
        # === TABLEAU DES DERNIÈRES DEMANDES ===
        # En-tête - sans cercle
        table_header = QFrame()
        table_header.setStyleSheet("""
            background: transparent;
            border: none;
        """)
        table_header_layout = QHBoxLayout(table_header)
        table_header_layout.setContentsMargins(0, 0, 0, 8)
        
        # Titre avec icône
        title_layout = QHBoxLayout()
        title_layout.setSpacing(10)
        
        if HAS_QT_AWESOME:
            title_icon = qta.icon('fa5s.list', color=self.COLORS['primary'])
            title_icon_label = QLabel()
            title_icon_label.setPixmap(title_icon.pixmap(20, 20))
        else:
            title_icon_label = QLabel("📋")
            title_icon_label.setStyleSheet("font-size: 20px;")
        
        title_layout.addWidget(title_icon_label)
        
        table_title = QLabel("Dernières demandes")
        table_title.setStyleSheet(f"""
            font-size: 18px;
            font-weight: 600;
            color: {self.COLORS['text']};
            background: transparent;
            border: none;
        """)
        title_layout.addWidget(table_title)
        
        table_header_layout.addLayout(title_layout)
        table_header_layout.addStretch()
        
        scroll_layout.addWidget(table_header)
        
        # Tableau
        self.dashboard_table = QTableWidget()
        self.dashboard_table.setColumnCount(4)
        self.dashboard_table.setHorizontalHeaderLabels(["Client", "Type", "Statut", "Date"])
        self.dashboard_table.setStyleSheet(f"""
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
                background: {self.COLORS['primary_light']};
                color: {self.COLORS['text']};
            }}
            QHeaderView::section {{
                background: #F8FAFC;
                padding: 12px 16px;
                border: none;
                border-bottom: 1px solid {self.COLORS['border']};
                font-weight: 600;
                color: {self.COLORS['text_secondary']};
                font-size: 12px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                text-align: center;
            }}
            QHeaderView::section:first {{
                border-radius: 12px 0 0 0;
            }}
            QHeaderView::section:last {{
                border-radius: 0 12px 0 0;
            }}
        """)
        self.dashboard_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.dashboard_table.verticalHeader().setVisible(False)
        self.dashboard_table.setShowGrid(False)
        self.dashboard_table.setAlternatingRowColors(False)
        self.dashboard_table.setMinimumHeight(280)
        self.dashboard_table.setSelectionBehavior(QTableWidget.SelectRows)
        
        scroll_layout.addWidget(self.dashboard_table)
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
    
    def load_data(self):
        """Charge les données depuis la base ou utilise des données d'exemple"""
        try:
            if DB_AVAILABLE:
                result = db.execute_one("SELECT COUNT(*) FROM visiteurs")
                clients = result['count'] if result else 0
                
                result = db.execute_one("SELECT COUNT(*) FROM demandes")
                demandes = result['count'] if result else 0
                
                result = db.execute_one("SELECT COUNT(*) FROM demandes WHERE statut = 'en_attente'")
                attente = result['count'] if result else 0
                
                result = db.execute_one("SELECT COUNT(*) FROM demandes WHERE statut IN ('traite', 'cloture')")
                traites = result['count'] if result else 0
                
                demandes_list = db.execute_query("""
                    SELECT v.nom, v.prenom, d.type_demande, d.statut, d.date_creation
                    FROM demandes d
                    JOIN visiteurs v ON d.visiteur_id = v.id
                    ORDER BY d.date_creation DESC
                    LIMIT 10
                """)
            else:
                clients = 156
                demandes = 89
                attente = 12
                traites = 77
                
                demandes_list = [
                    {'prenom': 'Jean', 'nom': 'Martin', 'type_demande': 'Certificat', 'statut': 'traite', 'date_creation': datetime.now() - timedelta(days=0)},
                    {'prenom': 'Sophie', 'nom': 'Bernard', 'type_demande': 'Attestation', 'statut': 'en_attente', 'date_creation': datetime.now() - timedelta(days=1)},
                    {'prenom': 'Pierre', 'nom': 'Durand', 'type_demande': 'Autorisation', 'statut': 'en_cours', 'date_creation': datetime.now() - timedelta(days=2)},
                    {'prenom': 'Marie', 'nom': 'Dubois', 'type_demande': 'Certificat', 'statut': 'traite', 'date_creation': datetime.now() - timedelta(days=3)},
                    {'prenom': 'Lucas', 'nom': 'Moreau', 'type_demande': 'Attestation', 'statut': 'traite', 'date_creation': datetime.now() - timedelta(days=4)},
                    {'prenom': 'Emma', 'nom': 'Laurent', 'type_demande': 'Autorisation', 'statut': 'en_attente', 'date_creation': datetime.now() - timedelta(days=5)},
                    {'prenom': 'Hugo', 'nom': 'Simon', 'type_demande': 'Certificat', 'statut': 'en_cours', 'date_creation': datetime.now() - timedelta(days=6)},
                    {'prenom': 'Chloé', 'nom': 'Michel', 'type_demande': 'Attestation', 'statut': 'traite', 'date_creation': datetime.now() - timedelta(days=7)},
                ]
            
            # Mettre à jour les statistiques
            values = [clients, demandes, attente, traites]
            for i, label in enumerate(self.value_labels):
                label.setText(str(values[i]))
            
            # Remplir le tableau
            self.dashboard_table.setRowCount(len(demandes_list) if demandes_list else 0)
            
            if demandes_list:
                status_colors = {
                    'en_attente': self.COLORS['warning'],
                    'en_cours': self.COLORS['primary'],
                    'traite': self.COLORS['success'],
                    'cloture': self.COLORS['text_secondary']
                }
                status_labels = {
                    'en_attente': 'En attente',
                    'en_cours': 'En cours',
                    'traite': 'Traité',
                    'cloture': 'Clôturé'
                }
                
                for row, d in enumerate(demandes_list):
                    # Client - centré
                    client_name = f"{d.get('prenom', '')} {d.get('nom', '')}".strip() or "Inconnu"
                    client_item = QTableWidgetItem(client_name)
                    client_item.setForeground(QColor(self.COLORS['text']))
                    client_item.setTextAlignment(Qt.AlignCenter)
                    self.dashboard_table.setItem(row, 0, client_item)
                    
                    # Type - centré
                    type_value = d.get('type_demande', 'Non spécifié')
                    type_item = QTableWidgetItem(type_value)
                    type_item.setForeground(QColor(self.COLORS['text']))
                    type_item.setTextAlignment(Qt.AlignCenter)
                    self.dashboard_table.setItem(row, 1, type_item)
                    
                    # Statut - centré
                    statut = d.get('statut', 'inconnu')
                    color = status_colors.get(statut, self.COLORS['text_secondary'])
                    label = status_labels.get(statut, statut)
                    statut_item = QTableWidgetItem(label)
                    statut_item.setForeground(QColor(color))
                    statut_item.setTextAlignment(Qt.AlignCenter)
                    self.dashboard_table.setItem(row, 2, statut_item)
                    
                    # Date - centré
                    date_obj = d.get('date_creation')
                    if date_obj:
                        date_str = date_obj.strftime("%d/%m/%Y") if hasattr(date_obj, 'strftime') else str(date_obj)
                    else:
                        date_str = ""
                    date_item = QTableWidgetItem(date_str)
                    date_item.setForeground(QColor(self.COLORS['text_secondary']))
                    date_item.setTextAlignment(Qt.AlignCenter)
                    self.dashboard_table.setItem(row, 3, date_item)
                
                for row in range(len(demandes_list)):
                    self.dashboard_table.setRowHeight(row, 44)
                    
        except Exception as e:
            print(f"Erreur dashboard: {e}")
            self._load_demo_data()
    
    def _load_demo_data(self):
        """Charge des données de démonstration"""
        values = [156, 89, 12, 77]
        for i, label in enumerate(self.value_labels):
            label.setText(str(values[i]))
        
        demos = [
            ("Jean Martin", "Certificat", "Traité", "24/07/2026"),
            ("Sophie Bernard", "Attestation", "En attente", "23/07/2026"),
            ("Pierre Durand", "Autorisation", "En cours", "22/07/2026"),
            ("Marie Dubois", "Certificat", "Traité", "21/07/2026"),
            ("Lucas Moreau", "Attestation", "Traité", "20/07/2026"),
            ("Emma Laurent", "Autorisation", "En attente", "19/07/2026"),
            ("Hugo Simon", "Certificat", "En cours", "18/07/2026"),
            ("Chloé Michel", "Attestation", "Traité", "17/07/2026"),
        ]
        
        status_colors = {
            'En attente': self.COLORS['warning'],
            'En cours': self.COLORS['primary'],
            'Traité': self.COLORS['success'],
            'Clôturé': self.COLORS['text_secondary']
        }
        
        self.dashboard_table.setRowCount(len(demos))
        for row, (client, type_, statut, date_) in enumerate(demos):
            client_item = QTableWidgetItem(client)
            client_item.setForeground(QColor(self.COLORS['text']))
            client_item.setTextAlignment(Qt.AlignCenter)
            self.dashboard_table.setItem(row, 0, client_item)
            
            type_item = QTableWidgetItem(type_)
            type_item.setForeground(QColor(self.COLORS['text']))
            type_item.setTextAlignment(Qt.AlignCenter)
            self.dashboard_table.setItem(row, 1, type_item)
            
            color = status_colors.get(statut, self.COLORS['text_secondary'])
            statut_item = QTableWidgetItem(statut)
            statut_item.setForeground(QColor(color))
            statut_item.setTextAlignment(Qt.AlignCenter)
            self.dashboard_table.setItem(row, 2, statut_item)
            
            date_item = QTableWidgetItem(date_)
            date_item.setForeground(QColor(self.COLORS['text_secondary']))
            date_item.setTextAlignment(Qt.AlignCenter)
            self.dashboard_table.setItem(row, 3, date_item)
            
            self.dashboard_table.setRowHeight(row, 44)