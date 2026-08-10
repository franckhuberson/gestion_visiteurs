"""
Page des statistiques - SIGB-CI
Graphiques et indicateurs avancés
"""
import sys
import os
from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QComboBox,
    QMessageBox, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.database.connexion import db
from src.gui.style import get_app_theme

# Import matplotlib pour les graphiques
try:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    plt.rcParams['font.family'] = 'Segoe UI'
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("⚠️ Matplotlib non installé. Installez avec: pip install matplotlib")


class StatsPage(QWidget):
    """Page des statistiques avec graphiques"""
    
    # Couleurs harmonisées avec le thème global SIGB-CI
    COLORS = get_app_theme()
    COLORS.update({
        'card_bg': '#FFFFFF',
        'shadow': 'rgba(15, 23, 42, 0.08)',
        'shadow_hover': 'rgba(15, 23, 42, 0.15)',
    })
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_loaded = False
        self.setup_ui()
        self.apply_styles()
    
    def apply_styles(self):
        """Applique les styles CSS - Style SIGB-CI"""
        self.setStyleSheet(f"""
            QWidget#statsContainer {{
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
            
            /* Cartes KPI */
            QFrame#kpiCard {{
                background: {self.COLORS['white']};
                border-radius: 16px;
                border: 1px solid {self.COLORS['border']};
                min-height: 90px;
                padding: 4px;
            }}
            QFrame#kpiCard:hover {{
                border-color: {self.COLORS['primary']};
            }}
            
            QLabel#kpiValue {{
                font-size: 28px;
                font-weight: 700;
                color: {self.COLORS['text']};
                background: transparent;
                letter-spacing: -0.5px;
            }}
            QLabel#kpiLabel {{
                font-size: 13px;
                font-weight: 500;
                color: {self.COLORS['text_secondary']};
                background: transparent;
            }}
            QLabel#kpiIcon {{
                font-size: 28px;
                background: transparent;
            }}
            
            /* Cartes graphiques */
            QFrame#chartCard {{
                background: {self.COLORS['white']};
                border-radius: 16px;
                border: 1px solid {self.COLORS['border']};
                padding: 16px;
            }}
            
            QLabel#chartTitle {{
                font-size: 16px;
                font-weight: 600;
                color: {self.COLORS['text']};
                padding: 8px 0;
                background: transparent;
            }}
            
            /* ComboBox */
            QComboBox {{
                border: 2px solid {self.COLORS['border']};
                border-radius: 12px;
                padding: 8px 14px;
                font-size: 13px;
                min-height: 38px;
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
            
            /* Bouton Rafraîchir */
            QPushButton#refreshBtn {{
                background: {self.COLORS['primary']};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 8px 20px;
                font-weight: 600;
                font-size: 14px;
                min-height: 38px;
                font-family: 'Segoe UI', Inter, sans-serif;
            }}
            QPushButton#refreshBtn:hover {{
                background: {self.COLORS['primary_light']};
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
        """)
    
    def setup_ui(self):
        """Configure l'interface"""
        self.setObjectName("statsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.setSpacing(12)

        header_left = QVBoxLayout()
        header_left.setSpacing(2)

        title = QLabel("")
        title.setObjectName("sectionTitle")
        header_left.addWidget(title)

        header_layout.addLayout(header_left)
        header_layout.addStretch()

        period_layout = QHBoxLayout()
        period_layout.setSpacing(8)

        lbl_period = QLabel("Période")
        lbl_period.setStyleSheet(f"font-weight: 600; color: {self.COLORS['text']}; background: transparent;")
        period_layout.addWidget(lbl_period)

        self.combo_period = QComboBox()
        self.combo_period.setStyleSheet("""
            QComboBox {
                border: none;
                background: transparent;
                padding: 0;
                color: #111827;
            }
            QComboBox::drop-down {
                border: none;
                width: 0px;
                background: transparent;
            }
        """)
        self.combo_period.addItems(["7 jours", "30 jours", "90 jours", "6 mois", "1 an"])
        self.combo_period.setCurrentIndex(1)
        self.combo_period.currentTextChanged.connect(self.load_stats)
        period_layout.addWidget(self.combo_period)

        header_layout.addLayout(period_layout)
        main_layout.addWidget(header)
        
        # === ZONE SCROLLABLE ===
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(20)
        scroll_layout.setContentsMargins(32, 24, 32, 32)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # === LIGNE DES KPI - ALIGNÉS SUR 4 COLONNES ===
        kpi_layout = QHBoxLayout()
        kpi_layout.setSpacing(16)
        kpi_layout.setContentsMargins(0, 0, 0, 0)
        
        self.kpi_cards = []
        kpis = [
            ("👥", "Clients", "0", self.COLORS['primary']),
            ("📋", "Demandes", "0", self.COLORS['info']),
            ("✅", "Traités", "0", self.COLORS['success']),
            ("⏳", "En attente", "0", self.COLORS['warning'])
        ]
        
        for i, (icon, label, value, color) in enumerate(kpis):
            card = self.create_kpi_card(icon, label, value, color)
            self.kpi_cards.append(card)
            kpi_layout.addWidget(card)
        
        scroll_layout.addLayout(kpi_layout)
        
        # === GRAPHIQUES ===
        if HAS_MATPLOTLIB:
            # Graphique 1: Évolution des demandes
            chart1 = self.create_chart_card("📈 Évolution des demandes")
            self.chart1_figure = chart1
            scroll_layout.addWidget(chart1)
            
            # Graphique 2: Répartition par type
            chart2 = self.create_chart_card("📊 Répartition par type de demande")
            self.chart2_figure = chart2
            scroll_layout.addWidget(chart2)
        else:
            # Message si matplotlib non installé
            msg = QLabel("⚠️ Matplotlib non installé. Les graphiques ne sont pas disponibles.\nInstallez avec: pip install matplotlib")
            msg.setStyleSheet(f"""
                color: {self.COLORS['danger']}; 
                font-size: 14px; 
                padding: 20px; 
                background: #FEF2F2; 
                border-radius: 12px; 
                border: 1px solid {self.COLORS['danger']};
            """)
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            scroll_layout.addWidget(msg)
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)
    
    def create_kpi_card(self, icon: str, label: str, value: str, color: str):
        """Crée une carte KPI"""
        card = QFrame()
        card.setObjectName("kpiCard")
        card.setMinimumWidth(180)
        
        layout = QHBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Icône avec fond coloré
        icon_container = QFrame()
        icon_container.setFixedSize(48, 48)
        icon_container.setStyleSheet(f"""
            background: {color}15;
            border-radius: 12px;
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_label = QLabel(icon)
        icon_label.setObjectName("kpiIcon")
        icon_label.setStyleSheet(f"font-size: 22px; background: transparent;")
        icon_layout.addWidget(icon_label)
        
        layout.addWidget(icon_container)
        
        # Texte
        text_layout = QVBoxLayout()
        text_layout.setSpacing(0)
        
        value_label = QLabel(value)
        value_label.setObjectName("kpiValue")
        text_layout.addWidget(value_label)
        
        label_label = QLabel(label)
        label_label.setObjectName("kpiLabel")
        text_layout.addWidget(label_label)
        
        layout.addLayout(text_layout)
        layout.addStretch()
        
        # Stocker les références pour mise à jour
        card.value_label = value_label # pyright: ignore[reportAttributeAccessIssue]
        
        return card
    
    def create_chart_card(self, title: str):
        """Crée une carte contenant un graphique"""
        card = QFrame()
        card.setObjectName("chartCard")
        layout = QVBoxLayout(card)
        layout.setSpacing(8)
        
        title_label = QLabel(title)
        title_label.setObjectName("chartTitle")
        layout.addWidget(title_label)
        
        # Créer la figure matplotlib
        if HAS_MATPLOTLIB:
            fig = Figure(figsize=(8, 4), dpi=100, facecolor='white') # pyright: ignore[reportPossiblyUnboundVariable]
            fig.subplots_adjust(left=0.08, right=0.95, top=0.92, bottom=0.15)
            
            canvas = FigureCanvas(fig) # pyright: ignore[reportPossiblyUnboundVariable]
            canvas.setMinimumHeight(300)
            canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            layout.addWidget(canvas)
            
            card.figure = fig # pyright: ignore[reportAttributeAccessIssue]
            card.canvas = canvas # pyright: ignore[reportAttributeAccessIssue]
            card.ax = fig.add_subplot(111) # pyright: ignore[reportAttributeAccessIssue]
        
        return card
    
    def load_stats(self):
        """Charge toutes les statistiques"""
        period_text = self.combo_period.currentText()
        days = {
            "7 jours": 7,
            "30 jours": 30,
            "90 jours": 90,
            "6 mois": 180,
            "1 an": 365
        }.get(period_text, 30)
        
        self.load_kpis(days)
        
        if HAS_MATPLOTLIB:
            self.load_charts(days)
    
    def load_kpis(self, days: int):
        """Charge les indicateurs KPI"""
        try:
            # Total clients
            result = db.execute_one("SELECT COUNT(*) FROM visiteurs")
            clients = result['count'] if result else 0
            
            # Total demandes
            result = db.execute_one("SELECT COUNT(*) FROM demandes")
            demandes = result['count'] if result else 0
            
            # Demandes traitées
            result = db.execute_one("SELECT COUNT(*) FROM demandes WHERE statut IN ('traite', 'cloture')")
            traites = result['count'] if result else 0
            
            # Demandes en attente
            result = db.execute_one("SELECT COUNT(*) FROM demandes WHERE statut = 'en_attente'")
            en_attente = result['count'] if result else 0
            
            # Mettre à jour les cartes
            values = [str(clients), str(demandes), str(traites), str(en_attente)]
            for i, card in enumerate(self.kpi_cards):
                if i < len(values):
                    card.value_label.setText(values[i])
                    
        except Exception as e:
            print(f"Erreur chargement KPI: {e}")
    
    def load_charts(self, days: int):
        """Charge les graphiques"""
        try:
            self.load_evolution_chart(days)
            self.load_pie_chart()
        except Exception as e:
            print(f"Erreur chargement graphiques: {e}")
    
    def load_evolution_chart(self, days: int):
        """Graphique d'évolution des demandes"""
        try:
            if not hasattr(self, 'chart1_figure') or not self.chart1_figure:
                return
            
            data = db.execute_query("""
                SELECT 
                    DATE(date_creation) as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN statut IN ('traite', 'cloture') THEN 1 ELSE 0 END) as traites
                FROM demandes
                WHERE date_creation >= NOW() - INTERVAL '%s days'
                GROUP BY DATE(date_creation)
                ORDER BY date
            """, (days,))
            
            if not data:
                fig = self.chart1_figure.figure # pyright: ignore[reportAttributeAccessIssue]
                ax = self.chart1_figure.ax # pyright: ignore[reportAttributeAccessIssue]
                ax.clear()
                ax.text(0.5, 0.5, 'Aucune donnée disponible', 
                       ha='center', va='center', fontsize=14, color='#94A3B8')
                ax.set_title('Évolution des demandes', fontsize=12, fontweight='bold')
                self.chart1_figure.canvas.draw() # pyright: ignore[reportAttributeAccessIssue]
                return
            
            dates = [d['date'].strftime('%d/%m') for d in data]
            total = [d['total'] for d in data]
            traites = [d['traites'] for d in data]
            
            fig = self.chart1_figure.figure # pyright: ignore[reportAttributeAccessIssue]
            ax = self.chart1_figure.ax # pyright: ignore[reportAttributeAccessIssue]
            ax.clear()
            
            x = range(len(dates))
            width = 0.35
            
            ax.bar([i - width/2 for i in x], total, width, label='Total demandes', color='#2563EB', alpha=0.8)
            ax.bar([i + width/2 for i in x], traites, width, label='Traitées', color='#22C55E', alpha=0.8)
            
            ax.set_xlabel('Date', fontsize=10)
            ax.set_ylabel('Nombre', fontsize=10)
            ax.set_title('Évolution des demandes', fontsize=12, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(dates, rotation=45, ha='right', fontsize=8)
            ax.legend(loc='upper left', fontsize=9)
            ax.grid(True, alpha=0.2, axis='y')
            
            self.chart1_figure.canvas.draw() # pyright: ignore[reportAttributeAccessIssue]
            
        except Exception as e:
            print(f"Erreur graphique évolution: {e}")
            try:
                fig = self.chart1_figure.figure # pyright: ignore[reportAttributeAccessIssue]
                ax = self.chart1_figure.ax # pyright: ignore[reportAttributeAccessIssue]
                ax.clear()
                ax.text(0.5, 0.5, f'Erreur: {str(e)}', 
                       ha='center', va='center', fontsize=12, color='#EF4444')
                ax.set_title('Évolution des demandes', fontsize=12, fontweight='bold')
                self.chart1_figure.canvas.draw() # pyright: ignore[reportAttributeAccessIssue]
            except:
                pass
    
    def load_pie_chart(self):
        """Graphique camembert - répartition par type"""
        try:
            if not hasattr(self, 'chart2_figure') or not self.chart2_figure:
                return
            
            data = db.execute_query("""
                SELECT type_demande, COUNT(*) as total
                FROM demandes
                GROUP BY type_demande
                ORDER BY total DESC
            """)
            
            if not data:
                fig = self.chart2_figure.figure # pyright: ignore[reportAttributeAccessIssue]
                ax = self.chart2_figure.ax # pyright: ignore[reportAttributeAccessIssue]
                ax.clear()
                ax.text(0.5, 0.5, 'Aucune donnée disponible', 
                       ha='center', va='center', fontsize=14, color='#94A3B8')
                ax.set_title('Répartition par type de demande', fontsize=12, fontweight='bold')
                self.chart2_figure.canvas.draw() # pyright: ignore[reportAttributeAccessIssue]
                return
            
            labels = [d['type_demande'] for d in data]
            sizes = [d['total'] for d in data]
            
            colors = ['#2563EB', '#3B82F6', '#F59E0B', '#22C55E', '#EF4444', 
                      '#06B6D4', '#8B5CF6', '#EC4899', '#14B8A6']
            
            fig = self.chart2_figure.figure # pyright: ignore[reportAttributeAccessIssue]
            ax = self.chart2_figure.ax # pyright: ignore[reportAttributeAccessIssue]
            ax.clear()
            
            wedges, texts, autotexts = ax.pie(
                sizes,
                labels=labels,
                autopct='%1.1f%%',
                colors=colors[:len(labels)],
                startangle=90,
                textprops={'fontsize': 10}
            )
            
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            ax.set_title('Répartition par type de demande', fontsize=12, fontweight='bold')
            
            self.chart2_figure.canvas.draw() # pyright: ignore[reportAttributeAccessIssue]
            
        except Exception as e:
            print(f"Erreur graphique camembert: {e}")
            try:
                fig = self.chart2_figure.figure # pyright: ignore[reportAttributeAccessIssue]
                ax = self.chart2_figure.ax # pyright: ignore[reportAttributeAccessIssue]
                ax.clear()
                ax.text(0.5, 0.5, f'Erreur: {str(e)}', 
                       ha='center', va='center', fontsize=12, color='#EF4444')
                ax.set_title('Répartition par type de demande', fontsize=12, fontweight='bold')
                self.chart2_figure.canvas.draw() # pyright: ignore[reportAttributeAccessIssue]
            except:
                pass