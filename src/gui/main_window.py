"""
Fenêtre principale - SIGB-CI Gestion des Clients
"""
import sys
import os
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QMessageBox
)
from PySide6.QtCore import Qt, QTimer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.security.auth import auth
from src.gui.pages.dashboard_page import DashboardPage
from src.gui.pages.clients_page import ClientsPage
from src.gui.pages.demandes_page import DemandesPage
from src.gui.pages.stats_page import StatsPage
from src.gui.pages.backups_page import BackupsPage
from src.gui.pages.settings_page import SettingsPage


class MainWindow(QMainWindow):
    """Fenêtre principale - Secretariat SIGB-CI"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Secretariat SIGB-CI")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 750)
        
        self.current_user = auth.current_user
        self.pages = {}
        self.nav_buttons = []
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
        self.navigate_to("dashboard")
    
    def center_window(self):
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background: #F1F5F9; }
            
            QFrame#sidebar {
                background: #0F172A;
                border-top-right-radius: 16px;
                border-bottom-right-radius: 16px;
                min-width: 200px;
                max-width: 230px;
            }
            
            QLabel#sidebarTitle {
                color: #F1F5F9;
                font-size: 18px;
                font-weight: 700;
                padding: 12px 16px;
            }
            
            QPushButton#navBtn {
                background: transparent;
                color: #94A3B8;
                border: none;
                border-radius: 10px;
                padding: 6px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 500;
                min-height: 30px;
            }
            QPushButton#navBtn:hover {
                background: rgba(255,255,255,0.06);
                color: #E2E8F0;
            }
            QPushButton#navBtn[active="true"] {
                background: rgba(79, 70, 229, 0.15);
                color: #818CF8;
                border-left: 3px solid #4F46E5;
            }
            
            QPushButton#navBtnLogout {
                background: transparent;
                color: #94A3B8;
                border: none;
                border-radius: 10px;
                padding: 6px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 500;
                min-height: 30px;
                margin-top: 8px;
            }
            QPushButton#navBtnLogout:hover {
                background: rgba(239, 68, 68, 0.1);
                color: #EF4444;
            }
            
            QLabel#userName {
                color: #F1F5F9;
                font-size: 13px;
                font-weight: 600;
            }
            QLabel#userRole {
                color: #94A3B8;
                font-size: 11px;
            }
            
            QFrame#contentArea {
                background: #F8FAFC;
                border-radius: 16px;
                margin: 8px;
            }
            
            QFrame#header {
                background: white;
                border-bottom: 1px solid #E2E8F0;
                border-top-left-radius: 16px;
                border-top-right-radius: 16px;
                min-height: 60px;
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
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        content_layout.addWidget(header)
        
        # Pages
        self.stacked = QStackedWidget()
        content_layout.addWidget(self.stacked)
        
        # Création des pages
        self.pages = {
            "dashboard": DashboardPage(self),
            "clients": ClientsPage(self),
            "demandes": DemandesPage(self),
            "stats": StatsPage(self),
            "backups": BackupsPage(self),
            "settings": SettingsPage(self)
        }
        
        for page in self.pages.values():
            self.stacked.addWidget(page)
        
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area, 1)
    
    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 12, 10, 12)
        sidebar_layout.setSpacing(2)
        
        title = QLabel("🏢 SIGB-CI")
        title.setObjectName("sidebarTitle")
        sidebar_layout.addWidget(title)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(255,255,255,0.06);")
        sidebar_layout.addWidget(sep)
        sidebar_layout.addSpacing(6)
        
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
        
        # User info
        user_frame = QFrame()
        user_frame.setStyleSheet("background: rgba(255,255,255,0.03); border-radius: 10px; padding: 4px;")
        user_layout = QVBoxLayout(user_frame)
        user_layout.setSpacing(2)
        
        user_name = QLabel(self.current_user.nom if self.current_user else "Utilisateur")
        user_name.setObjectName("userName")
        user_layout.addWidget(user_name)
        
        user_role = QLabel("Secrétaire")
        user_role.setObjectName("userRole")
        user_layout.addWidget(user_role)
        
        sidebar_layout.addWidget(user_frame)
        sidebar_layout.addSpacing(4)
        
        logout_btn = QPushButton("🚪  Déconnexion")
        logout_btn.setObjectName("navBtnLogout")
        logout_btn.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_btn)
        
        return sidebar
    
    def create_header(self):
        header = QFrame()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 12, 20, 12)
        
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
        
        date_label = QLabel(datetime.now().strftime("%d %B %Y"))
        date_label.setStyleSheet("color: #64748B; font-size: 13px;")
        header_layout.addWidget(date_label)
        
        return header
    
    def navigate_to(self, page_id):
        if page_id in self.pages:
            self.stacked.setCurrentWidget(self.pages[page_id])
            
            titles = {
                "dashboard": ("Tableau de bord", "Vue d'ensemble"),
                "clients": ("Clients", "Gestion des clients"),
                "demandes": ("Demandes", "Suivi des demandes"),
                "stats": ("Statistiques", "Analyse"),
                "backups": ("Sauvegardes", "Gestion des sauvegardes"),
                "settings": ("Paramètres", "Configuration")
            }
            
            title, subtitle = titles.get(page_id, ("Page", ""))
            self.page_title.setText(title)
            self.page_subtitle.setText(subtitle)
            
            for btn in self.nav_buttons:
                is_active = btn.property("page") == page_id
                btn.setProperty("active", is_active)
                self.style().polish(btn)
            
            # Charger les données de la page
            if page_id == "dashboard" and hasattr(self.pages[page_id], 'load_data'):
                self.pages[page_id].load_data()
            elif page_id == "clients" and hasattr(self.pages[page_id], 'load_clients'):
                self.pages[page_id].load_clients()
            elif page_id == "demandes" and hasattr(self.pages[page_id], 'load_demandes'):
                self.pages[page_id].load_demandes()
            elif page_id == "backups" and hasattr(self.pages[page_id], 'load_backups'):
                self.pages[page_id].load_backups()
    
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
            from gui.login_window import run_login
            QTimer.singleShot(100, run_login)