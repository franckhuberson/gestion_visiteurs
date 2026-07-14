"""
Configuration de l'application
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional, Dict, Any

# Charger les variables d'environnement
load_dotenv()

# Définir le chemin racine du projet
PROJECT_ROOT = Path(__file__).parent.parent.parent

class AppConfig:
    """Configuration principale de l'application"""
    
    # === APPLICATION ===
    APP_NAME = os.getenv('APP_NAME', 'SIGB-CI Gestion Visiteurs')
    APP_VERSION = os.getenv('APP_VERSION', '1.0.0')
    SESSION_TIMEOUT_MINUTES = int(os.getenv('SESSION_TIMEOUT_MINUTES', 30))
    SECRET_KEY = os.getenv('SECRET_KEY', 'CHANGE_ME')
    
    # === BASE DE DONNÉES ===
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 5432)),
        'dbname': os.getenv('DB_NAME', 'sigb_visiteurs'),
        'user': os.getenv('DB_USER', 'sigb_admin'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    # === CRYPTOGRAPHIE ===
    CRYPTO_KEY = os.getenv('CRYPTO_KEY', '')
    
    # === SAUVEGARDE ===
    BACKUP_LOCAL_PATH = Path(os.getenv('BACKUP_LOCAL_PATH', './data/backups/'))
    BACKUP_RETENTION_DAYS = int(os.getenv('BACKUP_RETENTION_DAYS', 30))
    
    # === CHEMINS ===
    PATHS = {
        'data': PROJECT_ROOT / 'data',
        'backups': PROJECT_ROOT / 'data' / 'backups',
        'logs': PROJECT_ROOT / 'data' / 'logs',
        'temp': PROJECT_ROOT / 'data' / 'temp',
    }
    
    @classmethod
    def get_dsn(cls) -> str:
        """Retourne la DSN PostgreSQL"""
        return f"postgresql://{cls.DB_CONFIG['user']}:{cls.DB_CONFIG['password']}@" \
               f"{cls.DB_CONFIG['host']}:{cls.DB_CONFIG['port']}/{cls.DB_CONFIG['dbname']}"
    
    @classmethod
    def get_path(cls, key: str) -> Path:
        """Retourne un chemin configuré"""
        return cls.PATHS.get(key, PROJECT_ROOT)
    
    @classmethod
    def ensure_directories(cls):
        """Crée tous les dossiers nécessaires"""
        for path in cls.PATHS.values():
            path.mkdir(parents=True, exist_ok=True)
        
        for backup_type in ['daily', 'incremental', 'weekly', 'monthly']:
            (cls.PATHS['backups'] / backup_type).mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def is_cloud_enabled(cls) -> bool:
        """Vérifie si le cloud est activé"""
        return False  # Simplifié pour le moment
    
    @classmethod
    def validate(cls) -> Dict[str, Any]:
        """Valide la configuration"""
        issues = []
        warnings = []
        
        if not cls.CRYPTO_KEY:
            issues.append("CRYPTO_KEY non définie dans .env")
        
        if cls.SECRET_KEY == 'CHANGE_ME':
            warnings.append("SECRET_KEY utilise la valeur par défaut")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'warnings': warnings
        }

# Initialiser les dossiers au chargement
AppConfig.ensure_directories()