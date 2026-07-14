"""
Point d'entrée principal - SIGB-CI
"""
import sys
import os

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Vérifier PySide6
try:
    from PySide6.QtWidgets import QApplication
    print("✅ PySide6 chargé avec succès")
except ImportError as e:
    print(f"❌ PySide6 non trouvé: {e}")
    print("Installez avec: pip install PySide6")
    sys.exit(1)

# Lancer l'application
from gui.login_window import run_login

if __name__ == "__main__":
    run_login()