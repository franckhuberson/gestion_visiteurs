"""
Fenêtre principale - SIGB-CI Gestion des Clients
Style conforme au design SIGB-CI
"""
import sys
import os
from datetime import datetime
import traceback
import locale

# Forcer la locale française pour les dates
try:
    locale.setlocale(locale.LC_TIME, 'fr_FR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_TIME, 'fra')
    except:
        pass

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QMessageBox, QScrollArea
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QAction

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.security.auth import auth
from src.gui.pages.dashboard_page import DashboardPage
from src.gui.pages.clients_page import ClientsPage
from src.gui.pages.demandes_page import DemandesPage
from src.gui.pages.stats_page import StatsPage
from src.gui.pages.backups_page import BackupsPage
from src.gui.pages.settings_page import SettingsPage
from src.gui.style import get_app_theme


class MainWindow(QMainWindow):
    """Fenêtre principale - Secretariat SIGB-CI"""
    
    # Couleurs harmonisées avec le design global
    COLORS = get_app_theme()
    COLORS.update({
        'sidebar': '#111827',
        'bg': '#F5F7FA',
        'white': '#FFFFFF',
    })
    
    def __init__(self):
        super().__init__()
        
        # === ACTIVER LES BOUTONS DE CONTRÔLE ===
        flags = Qt.WindowType.Window
        flags |= Qt.WindowType.WindowCloseButtonHint
        flags |= Qt.WindowType.WindowMinimizeButtonHint
        flags |= Qt.WindowType.WindowMaximizeButtonHint
        self.setWindowFlags(flags)
        
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1000, 650)
        self.resize(1100, 700)
        
        self.current_user = auth.current_user
        self.pages = {}
        self.nav_buttons = []
        self.page_factories = {
            "dashboard": lambda: DashboardPage(self),
            "clients": lambda: ClientsPage(self),
            "demandes": lambda: DemandesPage(self),
            "stats": lambda: StatsPage(self),
            "backups": lambda: BackupsPage(self),
            "settings": lambda: SettingsPage(self),
        }
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
        self._ensure_page("dashboard")
        self.navigate_to("dashboard")
    
    def center_window(self):
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def apply_styles(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                background: {self.COLORS['bg']};
                font-family: 'Inter', 'Segoe UI', sans-serif;
            }}
            
            /* Sidebar - Fond sombre #0F172A */
            QFrame#sidebar {{
                background: {self.COLORS['sidebar']};
                border-radius: 0px;
                min-width: 200px;
                max-width: 200px;
            }}
            
            QLabel#sidebarTitle {{
                color: {self.COLORS['white']};
                font-size: 20px;
                font-weight: 700;
                padding: 20px 16px 4px 16px;
                letter-spacing: 0.5px;
            }}
            QLabel#sidebarSubtitle {{
                color: {self.COLORS['text_secondary']};
                font-size: 12px;
                font-weight: 400;
                padding: 0 16px 16px 16px;
            }}
            
            /* Navigation */
            QPushButton#navBtn {{
                background: transparent;
                color: #94A3B8;
                border: none;
                border-radius: 8px;
                padding: 8px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 500;
                min-height: 34px;
                margin: 2px 10px;
            }}
            QPushButton#navBtn:hover {{
                background: rgba(255,255,255,0.06);
                color: #E2E8F0;
            }}
            QPushButton#navBtn[active="true"] {{
                background: rgba(37, 99, 235, 0.15);
                color: {self.COLORS['primary_light']};
                border-left: 3px solid {self.COLORS['primary']};
            }}
            
            /* Bouton Déconnexion - Danger */
            QPushButton#navBtnLogout {{
                background: rgba(239, 68, 68, 0.1);
                color: {self.COLORS['danger']};
                border-radius: 8px;
                padding: 8px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 500;
                min-height: 34px;
                margin: 8px 10px 0 10px;
            }}
            QPushButton#navBtnLogout:hover {{
                background: rgba(239, 68, 68, 0.2);
            }}
            
            /* Content Area */
            QFrame#contentArea {{
                background: {self.COLORS['bg']};
                border-radius: 0px;
            }}
            
            /* Header */
            QFrame#header {{
                background: {self.COLORS['white']};
                border-bottom: 1px solid {self.COLORS['border']};
                min-height: 60px;
                padding: 0 24px;
            }}
            
            QLabel#pageTitle {{
                font-size: 20px;
                font-weight: 700;
                color: {self.COLORS['text']};
            }}
            QLabel#pageSubtitle {{
                font-size: 13px;
                font-weight: 500;
                color: {self.COLORS['text_secondary']};
            }}
            
            QLabel#dateLabel {{
                color: {self.COLORS['text_secondary']};
                font-size: 12px;
                font-weight: 400;
            }}
            
            /* Scroll Area */
            QScrollArea {{
                border: none;
                background: transparent;
            }}
            QScrollBar:vertical {{
                background: #F1F5F9;
                width: 6px;
                border-radius: 3px;
            }}
            QScrollBar::handle:vertical {{
                background: #CBD5E1;
                border-radius: 3px;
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
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        
        # Content area
        content_area = QFrame()
        content_area.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        content_layout.addWidget(header)
        
        # Pages avec scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self.stacked = QStackedWidget()
        self.stacked.setStyleSheet("""
            QStackedWidget {
                background: transparent;
                padding: 0px;
            }
        """)
        
        scroll.setWidget(self.stacked)
        content_layout.addWidget(scroll, 1)
        
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area, 1)
    
    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 16, 0, 12)
        sidebar_layout.setSpacing(4)
        
        # Titre SIGB-CI
        title = QLabel("SIGB-CI")
        title.setObjectName("sidebarTitle")
        sidebar_layout.addWidget(title)
        
        # Sous-titre Secretariat
        subtitle = QLabel("Secretariat")
        subtitle.setObjectName("sidebarSubtitle")
        sidebar_layout.addWidget(subtitle)
        
        # Séparateur
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: rgba(255,255,255,0.06); margin: 0 14px;")
        sidebar_layout.addWidget(sep)
        sidebar_layout.addSpacing(8)
        
        # Menu Principal - Navigation
        nav_items = [
            ("📊", "Tableau de bord", "dashboard"),
            ("👥", "Clients", "clients"),
            ("📋", "Demandes", "demandes"),
            ("📈", "Statistiques", "stats"),
            ("💾", "Sauvegardes", "backups"),
            ("⚙️", "Paramètres", "settings")
        ]
        
        self.nav_buttons = []
        for icon, label, page_id in nav_items:
            btn = QPushButton(f"{icon}  {label}")
            btn.setObjectName("navBtn")
            btn.setProperty("page", page_id)
            btn.clicked.connect(lambda checked, p=page_id: self.navigate_to(p))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        sidebar_layout.addStretch()
        
        # Bouton Déconnexion
        logout_btn = QPushButton("🚪  Déconnexion")
        logout_btn.setObjectName("navBtnLogout")
        logout_btn.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_btn)
        
        return sidebar
    
    def create_header(self):
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 12, 24, 12)
        
        # Titre et sous-titre
        header_left = QVBoxLayout()
        header_left.setSpacing(2)
        
        self.page_title = QLabel("Tableau de bord")
        self.page_title.setObjectName("pageTitle")
        header_left.addWidget(self.page_title)
        
        self.page_subtitle = QLabel("Vue d'ensemble")
        self.page_subtitle.setObjectName("pageSubtitle")
        header_left.addWidget(self.page_subtitle)
        
        header_layout.addLayout(header_left)
        header_layout.addStretch()
        
        # === DATE EN FRANÇAIS ===
        now = datetime.now()
        
        # Dictionnaire des jours en français
        jours_fr = {
            0: 'Lundi', 1: 'Mardi', 2: 'Mercredi', 3: 'Jeudi',
            4: 'Vendredi', 5: 'Samedi', 6: 'Dimanche'
        }
        
        # Dictionnaire des mois en français
        mois_fr = {
            1: 'janvier', 2: 'février', 3: 'mars', 4: 'avril',
            5: 'mai', 6: 'juin', 7: 'juillet', 8: 'août',
            9: 'septembre', 10: 'octobre', 11: 'novembre', 12: 'décembre'
        }
        
        jour = jours_fr.get(now.weekday(), '')
        jour_num = now.day
        mois = mois_fr.get(now.month, '')
        annee = now.year
        
        date_str = f"{jour} {jour_num} {mois} {annee}"
        
        date_label = QLabel(date_str)
        date_label.setObjectName("dateLabel")
        header_layout.addWidget(date_label)
        
        return header
    
    def _ensure_page(self, page_id):
        if page_id in self.pages:
            return self.pages[page_id]

        factory = self.page_factories.get(page_id)
        if factory is None:
            return None

        try:
            page = factory()
            # Ne pas écraser le style des pages qui définissent déjà leur propre feuille de style.
            if not page.styleSheet().strip():
                page.setStyleSheet("background: transparent;")
            self.stacked.addWidget(page)
            self.pages[page_id] = page
            return page
        except Exception as e:
            print(f"Erreur lors de la création de la page '{page_id}': {e}")
            traceback.print_exc()
            return None

    def navigate_to(self, page_id):
        page = self._ensure_page(page_id)
        if page is None:
            return

        self.stacked.setCurrentWidget(page)
        
        titles = {
            "dashboard": ("Tableau de bord", "Vue d'ensemble"),
            "clients": ("Clients", "Gestion des clients"),
            "demandes": ("Demandes", "Suivi des demandes"),
            "stats": ("Statistiques", "Analyse des données"),
            "backups": ("Sauvegardes", "Gestion des sauvegardes"),
            "settings": ("Paramètres", "Configuration")
        }
        
        title, subtitle = titles.get(page_id, ("Page", ""))
        self.page_title.setText(title)
        self.page_subtitle.setText(subtitle)
        
        # Mettre à jour l'état actif des boutons
        for btn in self.nav_buttons:
            is_active = btn.property("page") == page_id
            btn.setProperty("active", is_active)
            self.style().polish(btn)
        
        # Charger les données de la page seulement au premier accès
        self.load_page_data(page_id)
    
    def load_page_data(self, page_id):
        """Charge les données de la page sélectionnée uniquement au premier accès."""
        page = self.pages.get(page_id)
        if page is None:
            return

        if getattr(page, "_data_loaded", False):
            return

        page._data_loaded = True

        try:
            if page_id == "dashboard" and hasattr(page, 'load_data'):
                page.load_data()
            elif page_id == "clients" and hasattr(page, 'load_clients'):
                page.load_clients()
            elif page_id == "demandes" and hasattr(page, 'load_demandes'):
                page.load_demandes()
            elif page_id == "backups" and hasattr(page, 'load_backups'):
                page.load_backups()
            elif page_id == "stats" and hasattr(page, 'load_stats'):
                page.load_stats()
        except Exception as e:
            print(f"Erreur lors du chargement de {page_id}: {e}")
    
    # === MÉTHODE AJOUTÉE POUR LE DASHBOARD ===
    def load_dashboard(self):
        """Recharge les données du dashboard"""
        if "dashboard" in self.pages:
            if hasattr(self.pages["dashboard"], 'load_data'):
                self.pages["dashboard"].load_data()
    
    def logout(self):
        reply = QMessageBox.question(
            self,
            "Déconnexion",
            "Voulez-vous vraiment vous déconnecter ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            auth.logout()
            self.close()
            from src.gui.login_window import run_login
            QTimer.singleShot(100, run_login)
