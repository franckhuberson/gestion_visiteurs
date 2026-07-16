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

# Import matplotlib pour les graphiques
try:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    plt.rcParams['font.family'] = 'Segoe UI'
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("⚠️ Matplotlib non installé. Installez avec: pip install matplotlib")


class StatsPage(QWidget):
    """Page des statistiques avec graphiques"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.apply_styles()
        
        # Charger les données après un court délai
        QTimer.singleShot(100, self.load_stats)
    
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget#statsContainer {
                background: #F8FAFC;
                border-radius: 16px;
            }
            
            QFrame#kpiCard {
                background: white;
                border-radius: 14px;
                border: 1px solid #E2E8F0;
                min-height: 80px;
            }
            
            QLabel#kpiValue {
                font-size: 28px;
                font-weight: 700;
                color: #0F172A;
            }
            
            QLabel#kpiLabel {
                font-size: 13px;
                color: #64748B;
            }
            
            QLabel#kpiIcon {
                font-size: 28px;
                background: transparent;
            }
            
            QFrame#chartCard {
                background: white;
                border-radius: 14px;
                border: 1px solid #E2E8F0;
                padding: 16px;
            }
            
            QLabel#chartTitle {
                font-size: 16px;
                font-weight: 600;
                color: #0F172A;
                padding: 8px 0;
            }
            
            QComboBox {
                border: 2px solid #E2E8F0;
                border-radius: 10px;
                padding: 8px 14px;
                font-size: 13px;
                min-height: 36px;
                background: #FFFFFF;
                color: #0F172A;
            }
            QComboBox:hover { border-color: #94A3B8; }
            QComboBox:focus { border-color: #4F46E5; }
            QComboBox::drop-down { border: none; width: 30px; }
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
            
            QPushButton#refreshBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                min-height: 36px;
            }
            QPushButton#refreshBtn:hover { background: #4338CA; }
            
            QScrollArea { border: none; background: transparent; }
        """)
    
    def setup_ui(self):
        """Configure l'interface"""
        self.setObjectName("statsContainer")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # En-tête
        header = QFrame()
        header.setStyleSheet("background: white; border-bottom: 1px solid #E2E8F0; padding: 12px 24px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        header_left = QVBoxLayout()
        header_left.setSpacing(2)
        
        title = QLabel("📈 Statistiques")
        title.setStyleSheet("font-size: 20px; font-weight: 700; color: #0F172A;")
        header_left.addWidget(title)
        
        subtitle = QLabel("Analyse de l'activité de l'agence")
        subtitle.setStyleSheet("font-size: 13px; color: #64748B;")
        header_left.addWidget(subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        # Période
        period_layout = QHBoxLayout()
        period_layout.setSpacing(8)
        
        lbl_period = QLabel("Période:")
        lbl_period.setStyleSheet("font-weight: 600; color: #334155;")
        period_layout.addWidget(lbl_period)
        
        self.combo_period = QComboBox()
        self.combo_period.addItems(["7 jours", "30 jours", "90 jours", "6 mois", "1 an"])
        self.combo_period.setCurrentIndex(1)
        self.combo_period.currentTextChanged.connect(self.load_stats)
        period_layout.addWidget(self.combo_period)
        
        header_layout.addLayout(period_layout)
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.setObjectName("refreshBtn")
        btn_refresh.clicked.connect(self.load_stats)
        header_layout.addWidget(btn_refresh)
        
        main_layout.addWidget(header)
        
        # Zone scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(16)
        scroll_layout.setContentsMargins(24, 20, 24, 20)
        
        # === LIGNE DES KPI ===
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(12)
        
        self.kpi_cards = []
        kpis = [
            ("👥", "Clients", "0", "#4F46E5"),
            ("📋", "Demandes", "0", "#7C3AED"),
            ("✅", "Taux conversion", "0%", "#10B981"),
            ("⏱", "Temps moyen", "0j", "#F59E0B")
        ]
        
        for i, (icon, label, value, color) in enumerate(kpis):
            card = self.create_kpi_card(icon, label, value, color)
            self.kpi_cards.append(card)
            kpi_grid.addWidget(card, i // 2, i % 2)
        
        scroll_layout.addLayout(kpi_grid)
        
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
            msg.setStyleSheet("color: #EF4444; font-size: 14px; padding: 20px; background: #FEF2F2; border-radius: 10px;")
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            scroll_layout.addWidget(msg)
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)
    
    def create_kpi_card(self, icon: str, label: str, value: str, color: str):
        """Crée une carte KPI"""
        card = QFrame()
        card.setObjectName("kpiCard")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        icon_label = QLabel(icon)
        icon_label.setObjectName("kpiIcon")
        icon_label.setStyleSheet(f"background: {color}15; padding: 10px; border-radius: 10px; font-size: 24px;")
        layout.addWidget(icon_label)
        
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
        card.value_label = value_label
        card.icon_label = icon_label
        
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
            fig = Figure(figsize=(8, 4), dpi=100, facecolor='white')
            fig.subplots_adjust(left=0.08, right=0.95, top=0.92, bottom=0.15)
            
            canvas = FigureCanvas(fig)
            canvas.setMinimumHeight(300)
            canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            layout.addWidget(canvas)
            
            card.figure = fig
            card.canvas = canvas
            card.ax = fig.add_subplot(111)
        
        return card
    
    def load_stats(self):
        """Charge toutes les statistiques"""
        # Récupérer la période sélectionnée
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
            
            # Taux de conversion (demandes traitées / total)
            result = db.execute_one("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN statut IN ('traite', 'cloture') THEN 1 ELSE 0 END) as traites
                FROM demandes
            """)
            total = result['total'] if result else 0
            traites = result['traites'] if result else 0
            taux = (traites / total * 100) if total > 0 else 0
            
            # Temps moyen de traitement
            result = db.execute_one("""
                SELECT AVG(EXTRACT(EPOCH FROM (date_traitement - date_creation))) as avg_time
                FROM demandes
                WHERE date_traitement IS NOT NULL AND statut IN ('traite', 'cloture')
            """)
            avg_time = result['avg_time'] if result and result['avg_time'] else 0
            if avg_time > 0:
                avg_days = avg_time / 86400  # Convertir en jours
                avg_str = f"{avg_days:.1f}j"
            else:
                avg_str = "N/A"
            
            # Mettre à jour les cartes
            values = [str(clients), str(demandes), f"{taux:.0f}%", avg_str]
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
            
            # Récupérer les données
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
                # Afficher un message si pas de données
                fig = self.chart1_figure.figure
                ax = self.chart1_figure.ax
                ax.clear()
                ax.text(0.5, 0.5, 'Aucune donnée disponible', 
                       ha='center', va='center', fontsize=14, color='#94A3B8')
                ax.set_title('Évolution des demandes', fontsize=12, fontweight='bold')
                self.chart1_figure.canvas.draw()
                return
            
            dates = [d['date'].strftime('%d/%m') for d in data]
            total = [d['total'] for d in data]
            traites = [d['traites'] for d in data]
            
            fig = self.chart1_figure.figure
            ax = self.chart1_figure.ax
            ax.clear()
            
            # Barres
            x = range(len(dates))
            width = 0.35
            
            ax.bar([i - width/2 for i in x], total, width, label='Total demandes', color='#4F46E5', alpha=0.8)
            ax.bar([i + width/2 for i in x], traites, width, label='Traitées', color='#10B981', alpha=0.8)
            
            ax.set_xlabel('Date', fontsize=10)
            ax.set_ylabel('Nombre', fontsize=10)
            ax.set_title('Évolution des demandes', fontsize=12, fontweight='bold')
            ax.set_xticks(x)
            ax.set_xticklabels(dates, rotation=45, ha='right', fontsize=8)
            ax.legend(loc='upper left', fontsize=9)
            ax.grid(True, alpha=0.2, axis='y')
            
            self.chart1_figure.canvas.draw()
            
        except Exception as e:
            print(f"Erreur graphique évolution: {e}")
            # Afficher un message d'erreur dans le graphique
            try:
                fig = self.chart1_figure.figure
                ax = self.chart1_figure.ax
                ax.clear()
                ax.text(0.5, 0.5, f'Erreur: {str(e)}', 
                       ha='center', va='center', fontsize=12, color='#EF4444')
                ax.set_title('Évolution des demandes', fontsize=12, fontweight='bold')
                self.chart1_figure.canvas.draw()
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
                fig = self.chart2_figure.figure
                ax = self.chart2_figure.ax
                ax.clear()
                ax.text(0.5, 0.5, 'Aucune donnée disponible', 
                       ha='center', va='center', fontsize=14, color='#94A3B8')
                ax.set_title('Répartition par type de demande', fontsize=12, fontweight='bold')
                self.chart2_figure.canvas.draw()
                return
            
            labels = [d['type_demande'] for d in data]
            sizes = [d['total'] for d in data]
            
            colors = ['#4F46E5', '#7C3AED', '#F59E0B', '#10B981', '#EF4444']
            
            fig = self.chart2_figure.figure
            ax = self.chart2_figure.ax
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
            
            self.chart2_figure.canvas.draw()
            
        except Exception as e:
            print(f"Erreur graphique camembert: {e}")
            try:
                fig = self.chart2_figure.figure
                ax = self.chart2_figure.ax
                ax.clear()
                ax.text(0.5, 0.5, f'Erreur: {str(e)}', 
                       ha='center', va='center', fontsize=12, color='#EF4444')
                ax.set_title('Répartition par type de demande', fontsize=12, fontweight='bold')
                self.chart2_figure.canvas.draw()
            except:
                pass