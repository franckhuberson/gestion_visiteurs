"""
Gestionnaire de configuration
SIGB-CI
"""
import os
import json
from pathlib import Path


class ConfigManager:
    """Gestionnaire de configuration de l'application"""
    
    def __init__(self, config_file=None):
        if config_file is None:
            config_file = Path(__file__).parent.parent.parent / "config.json"
        
        self.config_file = config_file
        self.config = {}
        self.defaults = {
            'company_name': 'SIGB-CI',
            'logo_path': '',
            'language': 'Français',
            'theme': 'Clair',
            'items_per_page': 50,
            'email_notifications': True,
            'smtp_server': '',
            'smtp_port': 587,
            'sender_email': '',
            'whatsapp_notifications': False,
            'whatsapp_default_number': '',
            'db_host': 'localhost',
            'db_port': 5432,
            'db_name': 'sigb_ci',
            'db_user': 'postgres',
            'db_password': '',
            'auto_backup': False,
            'backup_frequency': 'Quotidienne',
            'backup_time': '23:00',
            'backup_location': '',
            'backup_keep_count': 10
        }
        self.load()
    
    def load(self):
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = self.defaults.copy()
                self.save()
        except Exception as e:
            print(f"Erreur chargement config: {e}")
            self.config = self.defaults.copy()
    
    def save(self):
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur sauvegarde config: {e}")
    
    def get(self, key, default=None):
        return self.config.get(key, default if default is not None else self.defaults.get(key))
    
    def set(self, key, value):
        self.config[key] = value
    
    def reset(self):
        self.config = self.defaults.copy()
        self.save()
    
    @property
    def PATHS(self):
        """Dictionnaire des chemins"""
        base_dir = Path(__file__).parent.parent.parent
        data_dir = base_dir / 'data'
        return {
            'backups': data_dir / 'backups',
            'logs': data_dir / 'logs',
            'temp': data_dir / 'temp'
        }
    
    @property
    def DB_CONFIG(self):
        """Configuration de la base de données"""
        return {
            'host': self.get('db_host', 'localhost'),
            'port': self.get('db_port', 5432),
            'dbname': self.get('db_name', 'sigb_ci'),
            'user': self.get('db_user', 'postgres'),
            'password': self.get('db_password', '')
        }
    
    @property
    def SESSION_TIMEOUT_MINUTES(self):
        """Durée de session en minutes"""
        return 60


# === ALIAS POUR LA COMPATIBILITÉ ===
class AppConfig(ConfigManager):
    """Alias pour ConfigManager - Peut être instancié"""
    pass


# Instance globale
config = ConfigManager()