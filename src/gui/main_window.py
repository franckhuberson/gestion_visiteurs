"""
Fenêtre principale - SIGB-CI Gestion des Clients
Design professionnel avec barre latérale et dashboard
"""
import sys
import os
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QScrollArea, QGridLayout, QDialog,
    QComboBox, QTextEdit, QFileDialog
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.security.auth import auth
from src.database.connexion import db
from src.gui.client_form import ClientForm
from src.gui.demande_form import DemandeForm
from src.gui.stats_page import StatsPage
from src.gui.backups_page import BackupsPage
from src.gui.settings_page import SettingsPage


class MainWindow(QMainWindow):
    """Fenêtre principale - Gestion des Clients"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 750)
        
        self.current_user = auth.current_user
        
        self.client_form = None
        self.client_stack = None
        self.client_form_container = None
        
        self.demande_form = None
        self.demande_stack = None
        self.demande_form_container = None
        
        self.setup_ui()
        self.center_window()
        self.apply_styles()
        self.load_dashboard()
    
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
            
            QFrame#statCard {
                background: white;
                border-radius: 14px;
                border: 1px solid #E2E8F0;
                min-height: 80px;
            }
            QLabel#statValue {
                font-size: 24px;
                font-weight: 700;
                color: #0F172A;
            }
            QLabel#statLabel {
                font-size: 12px;
                color: #64748B;
            }
            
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
            
            QPushButton#tableActionBtn {
                background: #4F46E5;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 4px 12px;
                font-size: 12px;
                min-height: 28px;
            }
            QPushButton#tableActionBtn:hover { background: #4338CA; }
            
            QPushButton#tableActionBtnDanger {
                background: #EF4444;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 4px 12px;
                font-size: 12px;
                min-height: 28px;
            }
            QPushButton#tableActionBtnDanger:hover { background: #DC2626; }
            
            QScrollArea { border: none; background: transparent; }
            QStackedWidget { background: transparent; }
            
            QWidget#formContainer {
                background: #F8FAFC;
                border-radius: 12px;
            }
            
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
    
    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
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
            if page_id == "dashboard":
                btn.setProperty("active", True)
                self.style().polish(btn)
        
        sidebar_layout.addStretch()
        
        user_frame = QFrame()
        user_frame.setStyleSheet("background: rgba(255,255,255,0.03); border-radius: 10px; padding: 4px;")
        user_layout = QVBoxLayout(user_frame)
        user_layout.setSpacing(2)
        
        user_name = QLabel(self.current_user.nom if self.current_user else "Utilisateur")
        user_name.setObjectName("userName")
        user_layout.addWidget(user_name)
        
        role_text = "Secrétaire"
        user_role = QLabel(role_text)
        user_role.setObjectName("userRole")
        user_layout.addWidget(user_role)
        
        sidebar_layout.addWidget(user_frame)
        sidebar_layout.addSpacing(4)
        
        logout_btn = QPushButton("🚪  Déconnexion")
        logout_btn.setObjectName("navBtnLogout")
        logout_btn.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_btn)
        
        content_area = QFrame()
        content_area.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(0)
        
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
        
        content_layout.addWidget(header)
        
        self.stacked = QStackedWidget()
        content_layout.addWidget(self.stacked)
        
        self.pages = {}
        
        dashboard_page = self.create_dashboard_page()
        self.stacked.addWidget(dashboard_page)
        self.pages["dashboard"] = dashboard_page
        
        clients_page = self.create_clients_page()
        self.stacked.addWidget(clients_page)
        self.pages["clients"] = clients_page
        
        demandes_page = self.create_demandes_page()
        self.stacked.addWidget(demandes_page)
        self.pages["demandes"] = demandes_page
        
        stats_page = self.create_stats_page()
        self.stacked.addWidget(stats_page)
        self.pages["stats"] = stats_page
        
        backups_page = self.create_backups_page()
        self.stacked.addWidget(backups_page)
        self.pages["backups"] = backups_page
        
        settings_page = self.create_settings_page()
        self.stacked.addWidget(settings_page)
        self.pages["settings"] = settings_page
        
        self.stacked.setCurrentWidget(self.pages["dashboard"])
        
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area, 1)
    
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
            
            if page_id == "dashboard":
                self.load_dashboard()
            elif page_id == "clients":
                self.load_clients()
            elif page_id == "demandes":
                self.load_demandes()
    
    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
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
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(16, 12, 16, 12)
            card_layout.setSpacing(12)
            
            icon_label = QLabel(icon)
            icon_label.setObjectName("statIcon")
            icon_label.setStyleSheet(f"background: {color}15; padding: 10px; border-radius: 10px; font-size: 20px;")
            card_layout.addWidget(icon_label)
            
            text_layout = QVBoxLayout()
            text_layout.setSpacing(0)
            
            value_label = QLabel(value)
            value_label.setObjectName("statValue")
            text_layout.addWidget(value_label)
            
            label_label = QLabel(label)
            label_label.setObjectName("statLabel")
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
        scroll_layout.addWidget(self.dashboard_table)
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        return page
    
    def create_clients_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.client_stack = QStackedWidget()
        
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 16, 0, 16)
        list_layout.setSpacing(12)
        
        actions = QHBoxLayout()
        actions.setSpacing(10)
        
        btn_new = QPushButton("➕ Nouveau client")
        btn_new.setObjectName("actionBtn")
        btn_new.clicked.connect(self.show_add_client_form)
        actions.addWidget(btn_new)
        
        actions.addStretch()
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.setObjectName("actionBtnSecondary")
        btn_refresh.clicked.connect(self.load_clients)
        actions.addWidget(btn_refresh)
        
        list_layout.addLayout(actions)
        
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(6)
        self.clients_table.setHorizontalHeaderLabels(["Nom", "Prénom", "Email", "Téléphone", "Date", "Actions"])
        self.clients_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.clients_table.setShowGrid(False)
        self.clients_table.verticalHeader().setVisible(False)
        self.clients_table.setMinimumHeight(300)
        list_layout.addWidget(self.clients_table)
        
        self.client_form_container = QWidget()
        self.client_form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(self.client_form_container)
        form_layout.setContentsMargins(0, 16, 16, 16)
        form_layout.setSpacing(0)
        self.client_form_container.hide()
        
        self.client_stack.addWidget(list_widget)
        self.client_stack.addWidget(self.client_form_container)
        
        layout.addWidget(self.client_stack)
        
        return page
    
    def create_demandes_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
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
        btn_new.clicked.connect(self.show_add_demande_form)
        actions.addWidget(btn_new)
        
        actions.addStretch()
        
        lbl_filter = QLabel("Filtrer:")
        lbl_filter.setStyleSheet("font-weight: 600; color: #334155;")
        actions.addWidget(lbl_filter)
        
        self.combo_filter = QComboBox()
        self.combo_filter.addItems(["Tous", "En attente", "En cours", "Traité", "Clôturé"])
        self.combo_filter.currentTextChanged.connect(self.load_demandes)
        actions.addWidget(self.combo_filter)
        
        btn_export_excel = QPushButton("📊 Excel")
        btn_export_excel.setObjectName("exportBtn")
        btn_export_excel.clicked.connect(self.export_excel)
        actions.addWidget(btn_export_excel)
        
        btn_export_pdf = QPushButton("📄 PDF")
        btn_export_pdf.setObjectName("exportBtn")
        btn_export_pdf.clicked.connect(self.export_pdf)
        actions.addWidget(btn_export_pdf)
        
        btn_refresh = QPushButton("🔄 Actualiser")
        btn_refresh.setObjectName("actionBtnSecondary")
        btn_refresh.clicked.connect(self.load_demandes)
        actions.addWidget(btn_refresh)
        
        list_layout.addLayout(actions)
        
        self.demandes_table = QTableWidget()
        self.demandes_table.setColumnCount(6)
        self.demandes_table.setHorizontalHeaderLabels(["Client", "Type", "Statut", "Priorité", "Date", "Actions"])
        self.demandes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.demandes_table.setShowGrid(False)
        self.demandes_table.verticalHeader().setVisible(False)
        self.demandes_table.setAlternatingRowColors(True)
        self.demandes_table.setMinimumHeight(300)
        list_layout.addWidget(self.demandes_table)
        
        self.demande_form_container = QWidget()
        self.demande_form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(self.demande_form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(0)
        self.demande_form_container.hide()
        
        self.demande_stack.addWidget(list_widget)
        self.demande_stack.addWidget(self.demande_form_container)
        
        layout.addWidget(self.demande_stack)
        
        return page
    
    def create_stats_page(self):
        self.stats_page = StatsPage(self)
        return self.stats_page
    
    def create_backups_page(self):
        self.backups_page = BackupsPage(self)
        return self.backups_page
    
    def create_settings_page(self):
        self.settings_page = SettingsPage(self)
        self.settings_page.settings_updated.connect(self.on_settings_updated)
        return self.settings_page
    
    def on_settings_updated(self):
        if hasattr(self.settings_page, 'config'):
            theme = self.settings_page.config.get('theme', 'Clair')
        print("✅ Paramètres mis à jour")
    
    def show_add_client_form(self):
        self.show_client_form()
    
    def show_edit_client_form(self, client_data):
        self.show_client_form(client_data)
    
    def show_client_form(self, client_data=None):
        if not self.client_form_container:
            return
        
        if self.client_form:
            if self.client_form_container.layout():
                self.client_form_container.layout().removeWidget(self.client_form)
            self.client_form.deleteLater()
            self.client_form = None
        
        self.client_form = ClientForm(self, client_data)
        self.client_form.back_to_list.connect(self.hide_client_form)
        self.client_form.client_saved.connect(self.on_client_saved)
        
        if self.client_form_container.layout():
            self.client_form_container.layout().addWidget(self.client_form)
        
        self.client_form_container.show()
        
        if self.client_stack:
            self.client_stack.setCurrentWidget(self.client_form_container)
        
        self.page_title.setText("👤 Nouveau client" if not client_data else "✏️ Modifier le client")
        self.page_subtitle.setText("Remplissez les informations du client")
    
    def hide_client_form(self):
        if self.client_form_container:
            self.client_form_container.hide()
        
        if self.client_stack:
            self.client_stack.setCurrentIndex(0)
        
        self.page_title.setText("Clients")
        self.page_subtitle.setText("Gestion des clients enregistrés")
        
        self.load_clients()
    
    def on_client_saved(self):
        self.load_clients()
        self.load_dashboard()
    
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
        
        if self.demande_stack:
            self.demande_stack.setCurrentWidget(self.demande_form_container)
        
        self.page_title.setText("📋 Nouvelle demande" if not demande_data else "✏️ Modifier la demande")
        self.page_subtitle.setText("Remplissez les informations de la demande")
    
    def hide_demande_form(self):
        if self.demande_form_container:
            self.demande_form_container.hide()
        
        if self.demande_stack:
            self.demande_stack.setCurrentIndex(0)
        
        self.page_title.setText("Demandes")
        self.page_subtitle.setText("Suivi des demandes clients")
        
        self.load_demandes()
    
    def on_demande_saved(self):
        self.load_demandes()
        self.load_dashboard()
    
    def get_demandes_data(self):
        try:
            demandes = db.execute_query("""
                SELECT 
                    v.nom as client_nom, 
                    v.prenom as client_prenom,
                    v.email as client_email,
                    v.telephone as client_telephone,
                    d.type_demande,
                    d.date_creation,
                    d.commentaires
                FROM demandes d
                JOIN visiteurs v ON d.visiteur_id = v.id
                ORDER BY d.date_creation DESC
                LIMIT 1000
            """)
            
            if not demandes:
                return []
            
            result = []
            for d in demandes:
                result.append({
                    'Client': f"{d['client_prenom']} {d['client_nom']}",
                    'Email': d['client_email'] or '',
                    'Téléphone': d['client_telephone'] or '',
                    'Type de demande': d['type_demande'],
                    'Date': d['date_creation'].strftime("%d/%m/%Y %H:%M") if d['date_creation'] else '',
                    'Commentaires': d['commentaires'] or ''
                })
            
            return result
            
        except Exception as e:
            print(f"Erreur récupération données: {e}")
            return []
    
    def export_excel(self):
        try:
            from src.utils.exporter import exporter
            
            data = self.get_demandes_data()
            
            if not data:
                QMessageBox.warning(
                    self,
                    "⚠️ Aucune donnée",
                    "Aucune demande à exporter.",
                    QMessageBox.StandardButton.Ok
                )
                return
            
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Sauvegarder le fichier Excel",
                f"demandes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                "Fichiers Excel (*.xlsx)"
            )
            
            if not filename:
                return
            
            exporter.export_demandes_to_excel(data, filename)
            
            QMessageBox.information(
                self,
                "✅ Export réussi",
                f"Le fichier Excel a été exporté :\n{filename}\n\n"
                "📧 Vous pouvez l'envoyer par email au Directeur.",
                QMessageBox.StandardButton.Ok
            )
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de l'export Excel :\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )
    
    def export_pdf(self):
        try:
            from src.utils.exporter import exporter
            
            data = self.get_demandes_data()
            
            if not data:
                QMessageBox.warning(
                    self,
                    "⚠️ Aucune donnée",
                    "Aucune demande à exporter.",
                    QMessageBox.StandardButton.Ok
                )
                return
            
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Sauvegarder le fichier PDF",
                f"demandes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                "Fichiers PDF (*.pdf)"
            )
            
            if not filename:
                return
            
            exporter.export_demandes_to_pdf(data, filename)
            
            QMessageBox.information(
                self,
                "✅ Export réussi",
                f"Le fichier PDF a été exporté :\n{filename}\n\n"
                "📧 Vous pouvez l'envoyer par email au Directeur.",
                QMessageBox.StandardButton.Ok
            )
            
        except ImportError as e:
            if 'reportlab' in str(e):
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    "reportlab n'est pas installé.\n\n"
                    "Installez avec: pip install reportlab",
                    QMessageBox.StandardButton.Ok
                )
            else:
                QMessageBox.critical(
                    self,
                    "❌ Erreur",
                    f"Erreur lors de l'export PDF :\n{str(e)}",
                    QMessageBox.StandardButton.Ok
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Erreur",
                f"Erreur lors de l'export PDF :\n{str(e)}",
                QMessageBox.StandardButton.Ok
            )
    
    def load_dashboard(self):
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
                    
                    self.dashboard_table.setItem(row, 3, QTableWidgetItem(d['date_creation'].strftime("%d/%m/%Y")))
        except Exception as e:
            print(f"Erreur dashboard: {e}")
    
    def load_clients(self):
        try:
            clients = db.execute_query("""
                SELECT id, nom, prenom, email, telephone, date_arrivee
                FROM visiteurs
                ORDER BY date_arrivee DESC
                LIMIT 50
            """)
            
            self.clients_table.setRowCount(len(clients) if clients else 0)
            if clients:
                for row, c in enumerate(clients):
                    self.clients_table.setItem(row, 0, QTableWidgetItem(c['nom']))
                    self.clients_table.setItem(row, 1, QTableWidgetItem(c['prenom']))
                    self.clients_table.setItem(row, 2, QTableWidgetItem(c['email'] or '-'))
                    self.clients_table.setItem(row, 3, QTableWidgetItem(c['telephone'] or '-'))
                    self.clients_table.setItem(row, 4, QTableWidgetItem(c['date_arrivee'].strftime("%d/%m/%Y")))
                    
                    action_widget = QWidget()
                    action_layout = QHBoxLayout(action_widget)
                    action_layout.setContentsMargins(0, 0, 0, 0)
                    action_layout.setSpacing(4)
                    
                    btn_view = QPushButton("👁 Voir")
                    btn_view.setObjectName("tableActionBtn")
                    btn_view.clicked.connect(lambda checked, c=c: self.view_client(c))
                    
                    btn_edit = QPushButton("✏️")
                    btn_edit.setObjectName("tableActionBtn")
                    btn_edit.setFixedWidth(30)
                    btn_edit.clicked.connect(lambda checked, c=c: self.show_edit_client_form(c))
                    
                    btn_delete = QPushButton("🗑️")
                    btn_delete.setObjectName("tableActionBtnDanger")
                    btn_delete.setFixedWidth(30)
                    btn_delete.clicked.connect(lambda checked, c=c: self.delete_client(c))
                    
                    action_layout.addWidget(btn_view)
                    action_layout.addWidget(btn_edit)
                    action_layout.addWidget(btn_delete)
                    action_layout.addStretch()
                    
                    self.clients_table.setCellWidget(row, 5, action_widget)
        except Exception as e:
            print(f"Erreur clients: {e}")
    
    def load_demandes(self):
        try:
            filter_text = self.combo_filter.currentText() if hasattr(self, 'combo_filter') else "Tous"
            
            query = """
                SELECT d.id, d.type_demande, d.statut, d.priorite, d.date_creation,
                       d.commentaires,
                       v.nom as client_nom, v.prenom as client_prenom,
                       u.nom as agent_nom
                FROM demandes d
                JOIN visiteurs v ON d.visiteur_id = v.id
                LEFT JOIN utilisateurs u ON d.agent_id = u.id
            """
            
            conditions = []
            params = []
            
            if filter_text == "En attente":
                conditions.append("d.statut = 'en_attente'")
            elif filter_text == "En cours":
                conditions.append("d.statut = 'en_cours'")
            elif filter_text == "Traité":
                conditions.append("d.statut = 'traite'")
            elif filter_text == "Clôturé":
                conditions.append("d.statut = 'cloture'")
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            query += " ORDER BY d.date_creation DESC LIMIT 100"
            
            demandes = db.execute_query(query, tuple(params) if params else None)
            
            statut_colors = {
                'en_attente': '#F59E0B',
                'en_cours': '#3B82F6',
                'traite': '#10B981',
                'cloture': '#64748B'
            }
            
            statut_labels = {
                'en_attente': '⏳ En attente',
                'en_cours': '🔄 En cours',
                'traite': '✅ Traité',
                'cloture': '📌 Clôturé'
            }
            
            priorite_labels = {
                1: '🟢 Basse',
                2: '🔵 Normale',
                3: '🟡 Moyenne',
                4: '🟠 Haute',
                5: '🔴 Urgente'
            }
            
            self.demandes_table.setRowCount(len(demandes) if demandes else 0)
            if demandes:
                for row, d in enumerate(demandes):
                    self.demandes_table.setItem(row, 0, QTableWidgetItem(f"{d['client_prenom']} {d['client_nom']}"))
                    self.demandes_table.setItem(row, 1, QTableWidgetItem(d['type_demande']))
                    
                    statut_item = QTableWidgetItem(statut_labels.get(d['statut'], d['statut']))
                    statut_item.setForeground(QColor(statut_colors.get(d['statut'], '#64748B')))
                    self.demandes_table.setItem(row, 2, statut_item)
                    
                    self.demandes_table.setItem(row, 3, QTableWidgetItem(priorite_labels.get(d['priorite'], 'Normale')))
                    self.demandes_table.setItem(row, 4, QTableWidgetItem(d['date_creation'].strftime("%d/%m/%Y")))
                    
                    action_widget = QWidget()
                    action_layout = QHBoxLayout(action_widget)
                    action_layout.setContentsMargins(0, 0, 0, 0)
                    action_layout.setSpacing(4)
                    
                    btn_status = QPushButton("📌 Statut")
                    btn_status.setObjectName("tableActionBtn")
                    btn_status.clicked.connect(lambda checked, d=d: self.change_statut(d))
                    
                    btn_edit = QPushButton("✏️")
                    btn_edit.setObjectName("tableActionBtn")
                    btn_edit.setFixedWidth(30)
                    btn_edit.clicked.connect(lambda checked, d=d: self.show_edit_demande_form(d))
                    
                    btn_delete = QPushButton("🗑️")
                    btn_delete.setObjectName("tableActionBtnDanger")
                    btn_delete.setFixedWidth(30)
                    btn_delete.clicked.connect(lambda checked, d=d: self.delete_demande(d))
                    
                    action_layout.addWidget(btn_status)
                    action_layout.addWidget(btn_edit)
                    action_layout.addWidget(btn_delete)
                    action_layout.addStretch()
                    
                    self.demandes_table.setCellWidget(row, 5, action_widget)
                    
        except Exception as e:
            print(f"Erreur chargement demandes: {e}")
    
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
            'cloture': '📌 Clôturé'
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
            ('cloture', '📌 Clôturé')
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
        btn_save.clicked.connect(lambda: update_status())
        
        btn_layout.addWidget(btn_cancel)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        layout.addLayout(btn_layout)
        
        def update_status():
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
                self.load_dashboard()
                
            except Exception as e:
                QMessageBox.critical(dialog, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
        
        dialog.exec()
    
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
                self.load_dashboard()
            except Exception as e:
                QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def view_client(self, client):
        try:
            result = db.execute_one("""
                SELECT id, nom, prenom, email, telephone, 
                       type_piece, numero_piece, services, notes, 
                       date_arrivee, date_depart,
                       CASE WHEN piece_identite_chiffree IS NOT NULL THEN 'Oui' ELSE 'Non' END as recto,
                       CASE WHEN piece_verso_chiffree IS NOT NULL THEN 'Oui' ELSE 'Non' END as verso
                FROM visiteurs 
                WHERE id = %s
            """, (client['id'],))
            
            if not result:
                QMessageBox.warning(self, "Erreur", "Client non trouvé.", QMessageBox.StandardButton.Ok)
                return
            
            services = result['services'] if result['services'] else "Aucun"
            
            details = f"""
┌─────────────────────────────────────────┐
│            INFORMATIONS CLIENT           │
├─────────────────────────────────────────┤
│ Nom            : {result['nom']}
│ Prénom         : {result['prenom']}
│ Email          : {result['email'] or '-'}
│ Téléphone      : {result['telephone'] or '-'}
├─────────────────────────────────────────┤
│ Type de pièce  : {result['type_piece']}
│ Numéro pièce   : {result['numero_piece']}
│ Recto scanné   : {result['recto']}
│ Verso scanné   : {result['verso']}
├─────────────────────────────────────────┤
│ Services       : {services}
│ Notes          : {result['notes'] or '-'}
├─────────────────────────────────────────┤
│ Date arrivée   : {result['date_arrivee'].strftime('%d/%m/%Y à %H:%M') if result['date_arrivee'] else '-'}
│ Date départ    : {result['date_depart'].strftime('%d/%m/%Y à %H:%M') if result['date_depart'] else 'En cours'}
└─────────────────────────────────────────┘
            """
            
            QMessageBox.information(
                self,
                "👤 Détails du client",
                details,
                QMessageBox.StandardButton.Ok
            )
            
        except Exception as e:
            QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
    def delete_client(self, client):
        reply = QMessageBox.question(
            self,
            "🗑️ Supprimer le client",
            f"Êtes-vous sûr de vouloir supprimer {client['prenom']} {client['nom']} ?\n⚠️ Action irréversible.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                db.execute_query("DELETE FROM demandes WHERE visiteur_id = %s", (client['id'],))
                db.execute_query("DELETE FROM messages WHERE visiteur_id = %s", (client['id'],))
                db.execute_query("DELETE FROM visiteurs WHERE id = %s", (client['id'],))
                
                QMessageBox.information(self, "✅ Succès", "Client supprimé.", QMessageBox.StandardButton.Ok)
                self.load_clients()
                self.load_dashboard()
            except Exception as e:
                QMessageBox.critical(self, "❌ Erreur", f"Erreur: {str(e)}", QMessageBox.StandardButton.Ok)
    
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