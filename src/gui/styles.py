# src/gui/styles.py
"""
Styles personnalisés pour SIGB-CI - Design professionnel
Inspiré de Microsoft 365, Notion, Figma
"""
from PySide6.QtGui import QColor, QPalette

# === COULEURS DU THÈME ===
COLORS = {
    # Primaire
    'primary': '#4F46E5',
    'primary_dark': '#4338CA',
    'primary_light': '#818CF8',
    'primary_bg': '#EEF2FF',
    
    # Secondaire
    'secondary': '#7C3AED',
    'secondary_light': '#A78BFA',
    
    # Accent
    'accent': '#06B6D4',
    'accent_light': '#67E8F9',
    
    # Succès / Erreur / Avertissement
    'success': '#10B981',
    'success_bg': '#D1FAE5',
    'danger': '#EF4444',
    'danger_bg': '#FEE2E2',
    'warning': '#F59E0B',
    'warning_bg': '#FEF3C7',
    
    # Neutres
    'background': '#F8FAFC',
    'surface': '#FFFFFF',
    'text': '#0F172A',
    'text_secondary': '#64748B',
    'text_light': '#94A3B8',
    'border': '#E2E8F0',
    'border_focus': '#4F46E5',
    'shadow': 'rgba(15, 23, 42, 0.08)',
    'shadow_large': 'rgba(15, 23, 42, 0.15)',
    
    # Panel gauche
    'panel_start': '#0F172A',
    'panel_end': '#1E293B',
    'panel_text': '#F1F5F9',
    'panel_text_secondary': '#94A3B8',
}

# === POLICES ===
FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"
FONT_SIZES = {
    'h1': 28,
    'h2': 22,
    'h3': 18,
    'h4': 15,
    'body': 14,
    'small': 12,
    'tiny': 10,
}

def get_global_style():
    """Retourne le style global de l'application"""
    return f"""
    /* === STYLE GLOBAL === */
    * {{
        font-family: "{FONT_FAMILY}";
        font-size: {FONT_SIZES['body']}px;
    }}
    
    QMainWindow, QDialog {{
        background: {COLORS['background']};
    }}
    
    QWidget {{
        background: transparent;
        color: {COLORS['text']};
    }}
    
    QLabel {{
        color: {COLORS['text']};
    }}
    
    /* === SCROLLBARS === */
    QScrollBar:vertical {{
        width: 6px;
        background: transparent;
        border-radius: 3px;
        margin: 0px;
    }}
    
    QScrollBar::handle:vertical {{
        background: {COLORS['border']};
        border-radius: 3px;
        min-height: 30px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background: {COLORS['text_light']};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QScrollBar:horizontal {{
        height: 6px;
        background: transparent;
        border-radius: 3px;
        margin: 0px;
    }}
    
    QScrollBar::handle:horizontal {{
        background: {COLORS['border']};
        border-radius: 3px;
        min-width: 30px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background: {COLORS['text_light']};
    }}
    
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    """

def apply_global_style(app):
    """Applique le style global à l'application"""
    app.setStyleSheet(get_global_style())