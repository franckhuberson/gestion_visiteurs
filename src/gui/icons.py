"""
Gestion des icônes Font Awesome pour l'application
"""
from PySide6.QtGui import QFont, QFontDatabase, QIcon, QPixmap, QPainter, QColor
from PySide6.QtCore import Qt, QSize, QRect
from pathlib import Path
import os

# Font Awesome unicode mappings
FA_ICONS = {
    # Users & People
    'user': '\uf007',
    'users': '\uf0c0',
    'user_plus': '\uf234',
    'user_times': '\uf235',
    'user_edit': '\uf4ff',
    'user_lock': '\uf502',
    'user_check': '\uf4fc',
    
    # Actions
    'login': '\uf2f6',
    'logout': '\uf2f5',
    'plus': '\uf067',
    'minus': '\uf068',
    'times': '\uf00d',
    'check': '\uf00c',
    'edit': '\uf044',
    'trash': '\uf1f8',
    'search': '\uf002',
    'filter': '\uf0b0',
    'download': '\uf019',
    'upload': '\uf093',
    'save': '\uf0c7',
    'print': '\uf02f',
    'share': '\uf064',
    'copy': '\uf0c5',
    'paste': '\uf0ea',
    'undo': '\uf0e2',
    'redo': '\uf01e',
    
    # Navigation
    'home': '\uf015',
    'dashboard': '\uf0e4',
    'settings': '\uf013',
    'menu': '\uf0c9',
    'arrow_left': '\uf060',
    'arrow_right': '\uf061',
    'arrow_up': '\uf062',
    'arrow_down': '\uf063',
    'chevron_left': '\uf053',
    'chevron_right': '\uf054',
    'chevron_up': '\uf077',
    'chevron_down': '\uf078',
    
    # Security
    'lock': '\uf023',
    'unlock': '\uf09c',
    'shield': '\uf132',
    'key': '\uf084',
    'fingerprint': '\uf5b3',
    
    # Communication
    'envelope': '\uf0e0',
    'phone': '\uf095',
    'message': '\uf27a',
    'notification': '\uf0f3',
    'bell': '\uf0f3',
    
    # Business
    'building': '\uf1ad',
    'briefcase': '\uf0b1',
    'chart': '\uf080',
    'chart_pie': '\uf200',
    'clipboard': '\uf0ea',
    'file': '\uf15b',
    'files': '\uf0c5',
    'folder': '\uf07b',
    'folder_open': '\uf07c',
    'tag': '\uf02b',
    'tags': '\uf02c',
    'calendar': '\uf073',
    'clock': '\uf017',
    'history': '\uf1da',
    
    # Status
    'success': '\uf058',
    'warning': '\uf071',
    'error': '\uf057',
    'info': '\uf05a',
    'question': '\uf059',
    
    # Database/Cloud
    'database': '\uf1c0',
    'cloud': '\uf0c2',
    'cloud_upload': '\uf0ee',
    'cloud_download': '\uf0ed',
    'server': '\uf233',
    
    # Misc
    'cog': '\uf013',
    'wrench': '\uf0ad',
    'pencil': '\uf303',
    'trash_alt': '\uf2ed',
    'eye': '\uf06e',
    'eye_slash': '\uf070',
    'lock_open': '\uf3c1',
    'qr_code': '\uf029',
}

# Font Awesome Pro/Solid
FA_FONT_PATH = None

def get_font_awesome():
    """Charge la police Font Awesome"""
    try:
        import fontawesomefree as fa
        fa_path = Path(fa.__file__).parent / 'fontawesome-free-6.4.0-desktop' / 'otfs' / 'Font Awesome 6 Free-Solid-900.otf'
        if fa_path.exists():
            return str(fa_path)
    except:
        pass
    return None

def get_icon(icon_name: str, size: int = 20, color: str = '#1E293B') -> QIcon:
    """
    Crée une icône Font Awesome
    
    Args:
        icon_name: Nom de l'icône dans FA_ICONS
        size: Taille en pixels
        color: Couleur hex
    
    Returns:
        QIcon: Icône prête à l'emploi
    """
    if icon_name not in FA_ICONS:
        return QIcon()
    
    # Créer un pixmap
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    
    # Dessiner l'icône
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    # Définir la police
    font = QFont()
    font.setFamily('Font Awesome 6 Free')
    font.setPointSize(size)
    font.setWeight(QFont.Weight.Bold)
    painter.setFont(font)
    
    # Définir la couleur
    painter.setPen(QColor(color))
    
    # Dessiner le texte
    painter.drawText(QRect(0, 0, size, size), Qt.AlignmentFlag.AlignCenter, FA_ICONS[icon_name])
    painter.end()
    
    return QIcon(pixmap)

def get_icon_text(icon_name: str) -> str:
    """Retourne le caractère unicode de l'icône"""
    return FA_ICONS.get(icon_name, '')

def icon_html(icon_name: str, color: str = '#1E293B', size: str = '16px') -> str:
    """
    Génère du HTML pour utiliser une icône dans QLabel
    
    Args:
        icon_name: Nom de l'icône
        color: Couleur en hex
        size: Taille en px
    
    Returns:
        str: HTML prêt à l'emploi
    """
    unicode_char = FA_ICONS.get(icon_name, '')
    return f'<span style="font-family: "Font Awesome 6 Free"; font-weight: 900; color: {color}; font-size: {size};">{unicode_char}</span>'