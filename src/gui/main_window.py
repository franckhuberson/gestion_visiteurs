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
    QMessageBox, QScrollArea, QGridLayout
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.security.auth import auth
from src.database.connexion import db
from src.gui.client_form import ClientForm


class MainWindow(QMainWindow):
    """Fenêtre principale avec gestion des clients"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIGB-CI - Gestion des Clients")
        self.setMinimumSize(1000, 650)
        self.resize(1200, 750)
        
        self.current_user = auth.current_user
        self.client_form = None
        self.client_stack = None
        self.client_form_container = None
        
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
                padding: 10px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 500;
                min-height: 38px;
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
                padding: 10px 14px;
                text-align: left;
                font-size: 13px;
                font-weight: 500;
                min-height: 38px;
                margin-top: 10px;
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
        """)
    
    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # === SIDEBAR ===
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 16, 10, 16)
        sidebar_layout.setSpacing(2)
        
        title = QLabel("🏢 SIGB-CI")
        title.setObjectName("sidebarTitle")
        sidebar_layout.addWidget(title)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(255,255,255,0.06);")
        sidebar_layout.addWidget(sep)
        sidebar_layout.addSpacing(8)
        
        # Navigation
        nav_items = [
            ("📊", "Tableau de bord", "dashboard"),
            ("👥", "Clients", "clients"),
            ("📋", "Demandes", "demandes"),
            ("💬", "Messages", "messages"),
            ("📈", "Statistiques", "stats"),
            ("⚙️", "Paramètres", "settings")
        ]
        
        if self.current_user and self.current_user.is_directeur():
            nav_items.insert(5, ("👤", "Utilisateurs", "users"))
        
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
        
        # Profil
        user_frame = QFrame()
        user_frame.setStyleSheet("background: rgba(255,255,255,0.03); border-radius: 10px; padding: 6px;")
        user_layout = QVBoxLayout(user_frame)
        user_layout.setSpacing(2)
        
        user_name = QLabel(self.current_user.nom if self.current_user else "Utilisateur")
        user_name.setObjectName("userName")
        user_layout.addWidget(user_name)
        
        role_text = "Directeur" if self.current_user and self.current_user.is_directeur() else "Agent" if self.current_user and self.current_user.is_agent() else "Secrétaire"
        user_role = QLabel(role_text)
        user_role.setObjectName("userRole")
        user_layout.addWidget(user_role)
        
        sidebar_layout.addWidget(user_frame)
        sidebar_layout.addSpacing(6)
        
        logout_btn = QPushButton("🚪  Déconnexion")
        logout_btn.setObjectName("navBtnLogout")
        logout_btn.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_btn)
        
        # === CONTENU ===
        content_area = QFrame()
        content_area.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(0)
        
        # Header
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
        
        # Stack pour les pages
        self.stacked = QStackedWidget()
        content_layout.addWidget(self.stacked)
        
        # Créer les pages
        self.pages = {}
        
        # Page Dashboard
        dashboard_page = self.create_dashboard_page()
        self.stacked.addWidget(dashboard_page)
        self.pages["dashboard"] = dashboard_page
        
        # Page Clients (avec formulaire intégré)
        clients_page = self.create_clients_page()
        self.stacked.addWidget(clients_page)
        self.pages["clients"] = clients_page
        
        # Page Demandes
        demandes_page = self.create_demandes_page()
        self.stacked.addWidget(demandes_page)
        self.pages["demandes"] = demandes_page
        
        # Page Messages
        messages_page = self.create_messages_page()
        self.stacked.addWidget(messages_page)
        self.pages["messages"] = messages_page
        
        # Page Stats
        stats_page = self.create_stats_page()
        self.stacked.addWidget(stats_page)
        self.pages["stats"] = stats_page
        
        # Page Utilisateurs (Directeur)
        if self.current_user and self.current_user.is_directeur():
            users_page = self.create_users_page()
            self.stacked.addWidget(users_page)
            self.pages["users"] = users_page
        
        # Page Paramètres
        settings_page = self.create_settings_page()
        self.stacked.addWidget(settings_page)
        self.pages["settings"] = settings_page
        
        self.stacked.setCurrentWidget(self.pages["dashboard"])
        
        # Assemblage
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_area, 1)
    
    def navigate_to(self, page_id):
        if page_id in self.pages:
            self.stacked.setCurrentWidget(self.pages[page_id])
            
            titles = {
                "dashboard": ("Tableau de bord", "Vue d'ensemble"),
                "clients": ("Clients", "Gestion des clients"),
                "demandes": ("Demandes", "Suivi des demandes"),
                "messages": ("Messages", "Communications"),
                "stats": ("Statistiques", "Analyse"),
                "users": ("Utilisateurs", "Gestion des comptes"),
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
    
    # === PAGES ===
    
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
        
        # Stats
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
        
        # Tableau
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
        """Crée la page clients avec liste et formulaire intégré"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Stack pour basculer liste <-> formulaire
        self.client_stack = QStackedWidget()
        
        # === LISTE DES CLIENTS ===
        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 16, 0, 16)
        list_layout.setSpacing(12)
        
        # Actions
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
        
        # Tableau
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(6)
        self.clients_table.setHorizontalHeaderLabels(["Nom", "Prénom", "Email", "Téléphone", "Date", "Actions"])
        self.clients_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.clients_table.setShowGrid(False)
        self.clients_table.verticalHeader().setVisible(False)
        self.clients_table.setMinimumHeight(300)
        list_layout.addWidget(self.clients_table)
        
        # === FORMULAIRE CLIENT ===
        self.client_form_container = QWidget()
        self.client_form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(self.client_form_container)
        form_layout.setContentsMargins(0, 16, 16, 16)
        form_layout.setSpacing(0)
        self.client_form_container.hide()
        
        # Ajout au stack
        self.client_stack.addWidget(list_widget)
        self.client_stack.addWidget(self.client_form_container)
        
        layout.addWidget(self.client_stack)
        
        return page
    
    def create_demandes_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(12)
        
        label = QLabel("📋 Demandes")
        label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0F172A;")
        layout.addWidget(label)
        
        info = QLabel("📌 Gestion des demandes (à implémenter)")
        info.setStyleSheet("color: #64748B; font-size: 14px;")
        layout.addWidget(info)
        layout.addStretch()
        
        return page
    
    def create_messages_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(12)
        
        label = QLabel("💬 Messagerie")
        label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0F172A;")
        layout.addWidget(label)
        
        info = QLabel("📌 Messagerie (à implémenter)")
        info.setStyleSheet("color: #64748B; font-size: 14px;")
        layout.addWidget(info)
        layout.addStretch()
        
        return page
    
    def create_stats_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(12)
        
        label = QLabel("📈 Statistiques")
        label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0F172A;")
        layout.addWidget(label)
        
        info = QLabel("📊 Statistiques (à implémenter)")
        info.setStyleSheet("color: #64748B; font-size: 14px;")
        layout.addWidget(info)
        layout.addStretch()
        
        return page
    
    def create_users_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(12)
        
        label = QLabel("👤 Utilisateurs")
        label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0F172A;")
        layout.addWidget(label)
        
        info = QLabel("📌 Gestion des utilisateurs (à implémenter)")
        info.setStyleSheet("color: #64748B; font-size: 14px;")
        layout.addWidget(info)
        layout.addStretch()
        
        return page
    
    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 16, 0, 16)
        layout.setSpacing(12)
        
        label = QLabel("⚙️ Paramètres")
        label.setStyleSheet("font-size: 18px; font-weight: 600; color: #0F172A;")
        layout.addWidget(label)
        
        info = QLabel("📌 Configuration (à implémenter)")
        info.setStyleSheet("color: #64748B; font-size: 14px;")
        layout.addWidget(info)
        layout.addStretch()
        
        return page
    
    # === GESTION DU FORMULAIRE CLIENT ===
    
    def show_add_client_form(self):
        """Affiche le formulaire d'ajout de client"""
        self.show_client_form()
    
    def show_edit_client_form(self, client_data):
        """Affiche le formulaire de modification"""
        self.show_client_form(client_data)
    
    def show_client_form(self, client_data=None):
        """Affiche le formulaire client en pleine page"""
        # Vérifier que le conteneur existe
        if not self.client_form_container:
            return
        
        # Nettoyer l'ancien formulaire
        if self.client_form:
            # Supprimer le widget du layout
            if self.client_form_container.layout():
                self.client_form_container.layout().removeWidget(self.client_form)
            self.client_form.deleteLater()
            self.client_form = None
        
        # Créer le nouveau formulaire
        self.client_form = ClientForm(self, client_data)
        self.client_form.back_to_list.connect(self.hide_client_form)
        self.client_form.client_saved.connect(self.on_client_saved)
        
        # Ajouter au conteneur
        if self.client_form_container.layout():
            self.client_form_container.layout().addWidget(self.client_form)
        
        self.client_form_container.show()
        
        # Basculer vers le formulaire dans le stack
        if self.client_stack:
            self.client_stack.setCurrentWidget(self.client_form_container)
        
        # Mettre à jour le titre
        self.page_title.setText("👤 Nouveau client" if not client_data else "✏️ Modifier le client")
        self.page_subtitle.setText("Remplissez les informations du client")
    
    def hide_client_form(self):
        """Cache le formulaire et revient à la liste"""
        if self.client_form_container:
            self.client_form_container.hide()
        
        if self.client_stack:
            self.client_stack.setCurrentIndex(0)
        
        # Restaurer le titre
        self.page_title.setText("Clients")
        self.page_subtitle.setText("Gestion des clients enregistrés")
        
        self.load_clients()
    
    def on_client_saved(self):
        """Appelé après sauvegarde d'un client"""
        self.load_clients()
        self.load_dashboard()
    
    # === CHARGEMENT DES DONNÉES ===
    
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
                    
                    # Actions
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
    
    # === ACTIONS ===
    
    def view_client(self, client):
        """Affiche les détails d'un client"""
        result = db.execute_one("SELECT services FROM visiteurs WHERE id = %s", (client['id'],))
        services = result['services'] if result and result['services'] else "Aucun"
        
        QMessageBox.information(
            self,
            "👤 Client",
            f"Nom: {client['prenom']} {client['nom']}\n"
            f"Email: {client['email'] or '-'}\n"
            f"Téléphone: {client['telephone'] or '-'}\n"
            f"Date: {client['date_arrivee'].strftime('%d/%m/%Y')}\n"
            f"Services: {services}",
            QMessageBox.StandardButton.Ok
        )
    
    def delete_client(self, client):
        """Supprime un client"""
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