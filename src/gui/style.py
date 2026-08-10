from PySide6.QtWidgets import QApplication

APP_THEME = {
    'primary': '#2563EB',
    'primary_light': '#3B82F6',
    'primary_dark': '#1D4ED8',
    'secondary': '#7C3AED',
    'success': '#22C55E',
    'success_hover': '#16A34A',
    'success_dark': '#15803D',
    'warning': '#F59E0B',
    'warning_hover': '#D97706',
    'warning_dark': '#B45309',
    'danger': '#EF4444',
    'danger_hover': '#DC2626',
    'danger_dark': '#B91C1C',
    'info': '#3B82F6',
    'text': '#111827',
    'white': '#FFFFFF',
    'text_secondary': '#6B7280',
    'text_light': '#9CA3AF',
    'border': '#E5E7EB',
    'bg': '#F5F7FA',
    'surface': '#FFFFFF',
    'surface_alt': '#F8FAFC',
    'surface_muted': '#F1F5F9',
    'surface_hover': '#E2E8F0',
    'focus_ring': '#BFDBFE',
    'warning_soft': '#FFF7ED',
    'danger_soft': '#FEF2F2',
    'sidebar': '#111827',
    'shadow': 'rgba(15, 23, 42, 0.08)',
    'shadow_hover': 'rgba(15, 23, 42, 0.15)',
}


DEMANDE_STATUS_THEME = {
    'en_attente': {
        'color_token': 'warning',
        'label': 'En attente',
        'label_with_icon': '⏳ En attente',
    },
    'en_cours': {
        'color_token': 'primary',
        'label': 'En cours',
        'label_with_icon': '🔄 En cours',
    },
    'traite': {
        'color_token': 'success',
        'label': 'Traité',
        'label_with_icon': '✅ Traité',
    },
    'annule': {
        'color_token': 'danger',
        'label': 'Annulé',
        'label_with_icon': '❌ Annulé',
    },
    'cloture': {
        'color_token': 'text_secondary',
        'label': 'Clôturé',
        'label_with_icon': 'Clôturé',
    },
}


def get_app_theme() -> dict:
    return APP_THEME.copy()


def get_demande_status_map(theme: dict | None = None) -> dict:
    colors = APP_THEME if theme is None else theme
    return {
        status: {
            'color': colors[config['color_token']],
            'label': config['label'],
            'label_with_icon': config['label_with_icon'],
        }
        for status, config in DEMANDE_STATUS_THEME.items()
    }


def get_global_app_stylesheet() -> str:
    colors = APP_THEME
    return f"""
        QWidget {{
            font-family: 'Segoe UI', Inter, sans-serif;
            color: {colors['text']};
            background-color: transparent;
        }}

        QMainWindow, QStackedWidget, QFrame, QWidget {{
            background-color: transparent;
        }}

        QFrame#pageHeader, QFrame#header, QFrame#kpiCard, QFrame#chartCard {{
            background-color: {colors['surface']};
            border: 1px solid {colors['border']};
            border-radius: 16px;
        }}

        QLabel#sectionTitle, QLabel#pageTitle {{
            font-size: 24px;
            font-weight: 700;
            color: {colors['text']};
            background: transparent;
            letter-spacing: -0.3px;
        }}
        QLabel#sectionSubtitle, QLabel#pageSubtitle {{
            font-size: 14px;
            font-weight: 500;
            color: {colors['text_secondary']};
            background: transparent;
        }}

        QPushButton {{
            background-color: {colors['surface']};
            color: {colors['text']};
            border: 1px solid {colors['border']};
            border-radius: 10px;
            padding: 8px 14px;
            min-height: 32px;
            font-weight: 600;
            font-size: 12px;
        }}
        QPushButton:hover {{
            background-color: #F8FAFC;
            border-color: {colors['primary_light']};
        }}
        QPushButton:pressed {{
            background-color: #E2E8F0;
        }}
        QPushButton#actionBtn, QPushButton#primaryBtn, QPushButton#refreshBtn, QPushButton#saveBtn, QPushButton#exportBtn {{
            background-color: {colors['primary']};
            color: white;
            border: none;
        }}
        QPushButton#actionBtn:hover, QPushButton#primaryBtn:hover, QPushButton#refreshBtn:hover, QPushButton#saveBtn:hover, QPushButton#exportBtn:hover {{
            background-color: {colors['primary_light']};
        }}
        QPushButton#actionBtn:pressed, QPushButton#primaryBtn:pressed, QPushButton#refreshBtn:pressed, QPushButton#saveBtn:pressed, QPushButton#exportBtn:pressed {{
            background-color: {colors['primary_dark']};
        }}
        QPushButton#cancelBtn, QPushButton#backBtn, QPushButton#secondaryBtn {{
            background-color: #F1F5F9;
            color: {colors['text_secondary']};
            border: 1px solid {colors['border']};
        }}
        QPushButton#cancelBtn:hover, QPushButton#backBtn:hover, QPushButton#secondaryBtn:hover {{
            background-color: #E2E8F0;
            color: {colors['text']};
        }}
        QPushButton#exportBtn {{
            background-color: {colors['success']};
            color: white;
            border: none;
        }}
        QPushButton#exportBtn:hover {{ background-color: #16A34A; }}
        QPushButton#deleteBtn, QPushButton#clearBtn {{
            background-color: {colors['danger']};
            color: white;
            border: none;
        }}
        QPushButton#deleteBtn:hover, QPushButton#clearBtn:hover {{ background-color: #DC2626; }}

        QLineEdit, QComboBox, QTextEdit, QPlainTextEdit {{
            background-color: {colors['surface']};
            color: {colors['text']};
            border: 1px solid {colors['border']};
            border-radius: 12px;
            padding: 8px 12px;
            min-height: 38px;
        }}
        QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {colors['primary']};
        }}

        QTableWidget, QListWidget {{
            background-color: {colors['surface']};
            border: 1px solid {colors['border']};
            border-radius: 12px;
            gridline-color: #F1F5F9;
            alternate-background-color: #FBFDFF;
        }}
        QHeaderView::section {{
            background-color: {colors['surface_alt']};
            color: {colors['text_secondary']};
            border: none;
            border-bottom: 1px solid {colors['border']};
            padding: 10px 12px;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 11px;
        }}
        QTableWidget::item:selected, QListWidget::item:selected {{
            background-color: #EEF2FF;
            color: {colors['text']};
        }}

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

        QToolTip {{
            background-color: #111827;
            color: #F8FAFC;
            border: 1px solid #374151;
            border-radius: 6px;
            padding: 6px 10px;
            font-size: 12px;
            font-weight: 500;
        }}

        /* === STYLE POUR LES QMESSAGEBOX === */
        QMessageBox {{
            background-color: #FFFFFF;
            border: 2px solid #E5E7EB;
            border-radius: 16px;
            min-width: 400px;
            padding: 16px;
        }}
        QMessageBox QLabel {{
            color: #111827;
            background-color: #FFFFFF;
            font-family: 'Segoe UI', Inter, sans-serif;
            font-size: 14px;
            padding: 8px 0;
        }}
        QMessageBox QPushButton {{
            background-color: #2563EB;
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 28px;
            font-weight: 600;
            font-size: 14px;
            min-height: 38px;
            min-width: 100px;
            font-family: 'Segoe UI', Inter, sans-serif;
            margin: 4px 6px;
        }}
        QMessageBox QPushButton:hover {{
            background-color: #3B82F6;
        }}
        QMessageBox QPushButton:pressed {{
            background-color: #1D4ED8;
        }}

        QMessageBox QPushButton[text="Annuler"], QMessageBox QPushButton[text="No"], QMessageBox QPushButton[text="Non"], QMessageBox QPushButton[text="Cancel"] {{
            background-color: #F1F5F9;
            color: #475569;
            border: 1px solid #E5E7EB;
        }}
        QMessageBox QPushButton[text="Annuler"]:hover, QMessageBox QPushButton[text="No"]:hover, QMessageBox QPushButton[text="Non"]:hover, QMessageBox QPushButton[text="Cancel"]:hover {{
            background-color: #E5E7EB;
        }}
        QMessageBox QPushButton[text="Oui"], QMessageBox QPushButton[text="Yes"] {{
            background-color: #2563EB;
            color: white;
            border: none;
        }}
        QMessageBox QPushButton[text="Oui"]:hover, QMessageBox QPushButton[text="Yes"]:hover {{
            background-color: #3B82F6;
        }}
        QMessageBox QLabel[class="qt-icon-label"] {{
            background-color: transparent;
            padding: 10px;
        }}
        QMessageBox QLabel[text*="Erreur"] {{
            color: #EF4444;
        }}
    """


def apply_global_app_style(app: QApplication) -> None:
    app.setStyle('Fusion')
    app.setStyleSheet(get_global_app_stylesheet())
