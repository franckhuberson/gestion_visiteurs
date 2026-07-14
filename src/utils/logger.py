"""
Gestion des logs de l'application
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Optional
import os

def setup_logging(
    level: str = 'INFO',
    log_file: Optional[str] = None,
    max_bytes: int = 10_485_760,
    backup_count: int = 5
) -> None:
    """Configure le système de logging"""
    # Créer le dossier logs si nécessaire
    log_dir = Path('data/logs')
    log_dir.mkdir(parents=True, exist_ok=True)
    
    if log_file is None:
        timestamp = datetime.now().strftime('%Y%m%d')
        log_file = f'application_{timestamp}.log'
    
    log_path = log_dir / log_file
    
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper()))
    
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    logging.info(f"Logging configuré - Niveau: {level}, Fichier: {log_path}")

def get_logger(name: str) -> logging.Logger:
    """Obtient un logger pour un module spécifique"""
    return logging.getLogger(name)

class AuditLogger:
    """Logger dédié aux actions d'audit"""
    
    @staticmethod
    def log_action(
        utilisateur_id: int,
        action: str,
        details: str = None, # type: ignore
        ip_adresse: str = None # type: ignore
    ) -> bool:
        """Enregistre une action dans la table d'audit"""
        try:
            from ..database.connexion import db
            
            sql = """
                INSERT INTO logs_audit (utilisateur_id, action, details, ip_adresse)
                VALUES (%s, %s, %s, %s)
            """
            db.execute_query(sql, (utilisateur_id, action, details, ip_adresse))
            
            logger = get_logger('audit')
            logger.info(f"Action auditée: {action} (User: {utilisateur_id})")
            return True
            
        except Exception as e:
            logger = get_logger('audit')
            logger.error(f"Erreur lors de l'enregistrement de l'audit: {e}")
            return False