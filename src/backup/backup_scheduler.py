"""
Planificateur de sauvegardes automatiques
"""
import schedule
import time
import threading
import logging
from datetime import datetime

# Forcer l'encodage UTF-8 pour la console Windows
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

from src.backup.backup_manager import backup_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


class BackupScheduler:
    """Planificateur des sauvegardes automatiques"""
    
    def __init__(self):
        self.running = False
        self.thread = None
    
    def start(self):
        """Demarre le planificateur"""
        if self.running:
            return
        
        self.running = True
        
        # Planifier les sauvegardes
        # Toutes les 4 heures (incrementale)
        schedule.every(4).hours.do(
            lambda: backup_manager.create_backup('incrementale')
        )
        
        # Tous les jours a 02h00 (quotidienne)
        schedule.every().day.at("02:00").do(
            lambda: backup_manager.create_backup('quotidienne')
        )
        
        # Tous les dimanches a 03h00 (hebdomadaire)
        schedule.every().sunday.at("03:00").do(
            lambda: backup_manager.create_backup('hebdomadaire')
        )
        
        # 1er du mois a 04h00 (mensuelle)
        schedule.every().month.at("04:00").do(
            lambda: backup_manager.create_backup('mensuelle')
        )
        
        # Demarrer le thread
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        
        logger.info("[SUCCES] Planificateur de sauvegardes demarre")
        print("[SUCCES] Planificateur de sauvegardes demarre")
    
    def stop(self):
        """Arrete le planificateur"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logger.info("[INFO] Planificateur de sauvegardes arrete")
        print("[INFO] Planificateur de sauvegardes arrete")
    
    def _run(self):
        """Boucle principale du planificateur"""
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Verifier toutes les minutes


# Instance globale
scheduler = BackupScheduler()