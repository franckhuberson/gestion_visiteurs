"""
Gestionnaire de sauvegardes - SIGB-CI
Sauvegarde manuelle et automatique de la base de données
"""
import os
import subprocess
import datetime
import shutil
import zipfile
from pathlib import Path
from typing import Optional, Dict, Any, List
import logging

from src.database.connexion import db
from src.utils.config import AppConfig

# Import du cloud storage
try:
    from src.backup.cloud_storage import cloud_storage
    CLOUD_AVAILABLE = True
except ImportError:
    CLOUD_AVAILABLE = False
    print("⚠️ cloud_storage non disponible")

logger = logging.getLogger(__name__)


class BackupManager:
    """Gestionnaire de sauvegardes PostgreSQL"""
    
    def __init__(self):
        # Créer une instance de AppConfig
        self.config = AppConfig()
        
        self.backup_dir = self.config.PATHS['backups']
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Sous-dossiers par type
        self.daily_dir = self.backup_dir / 'daily'
        self.weekly_dir = self.backup_dir / 'weekly'
        self.monthly_dir = self.backup_dir / 'monthly'
        self.incremental_dir = self.backup_dir / 'incremental'
        
        for d in [self.daily_dir, self.weekly_dir, self.monthly_dir, self.incremental_dir]:
            d.mkdir(parents=True, exist_ok=True)
    
    def create_backup(self, backup_type: str = 'quotidienne', upload_cloud: bool = True) -> Dict[str, Any]:
        """
        Crée une sauvegarde de la base de données
        
        Args:
            backup_type: 'quotidienne', 'hebdomadaire', 'mensuelle', 'incrementale'
            upload_cloud: Si True, upload vers Google Drive
        
        Returns:
            Dict: Résultat de la sauvegarde
        """
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"sigb_backup_{backup_type}_{timestamp}.sql"
            
            # Déterminer le dossier de destination
            dest_dir = {
                'quotidienne': self.daily_dir,
                'hebdomadaire': self.weekly_dir,
                'mensuelle': self.monthly_dir,
                'incrementale': self.incremental_dir
            }.get(backup_type, self.daily_dir)
            
            filepath = dest_dir / filename
            
            # Construire la commande pg_dump
            db_config = self.config.DB_CONFIG  # CHANGÉ : self.config
            cmd = [
                'pg_dump',
                '-h', db_config['host'],
                '-p', str(db_config['port']),
                '-U', db_config['user'],
                '-d', db_config['dbname'],
                '-F', 'p',  # Format plain text
                '-v'        # Verbose
            ]
            
            # Définir le mot de passe via variable d'environnement
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            # Exécuter la commande
            with open(filepath, 'w', encoding='utf-8') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    env=env,
                    text=True
                )
            
            if result.returncode != 0:
                error_msg = result.stderr
                logger.error(f"Erreur pg_dump: {error_msg}")
                
                # Enregistrer l'échec
                self._save_backup_record(filename, backup_type, 0, 'echec', error_msg)
                return {
                    'success': False,
                    'message': f'Erreur pg_dump: {error_msg}',
                    'filename': filename
                }
            
            # Compresser le fichier
            zip_path = self._compress_file(filepath)
            
            # Supprimer le fichier SQL non compressé
            if zip_path:
                os.remove(filepath)
                final_path = zip_path
                size = os.path.getsize(zip_path)
            else:
                final_path = filepath
                size = os.path.getsize(filepath)
            
            # Enregistrer dans la base
            self._save_backup_record(filename, backup_type, size, 'succes', None)
            
            logger.info(f"✅ Sauvegarde créée: {filename} ({size} bytes)")
            
            result = {
                'success': True,
                'message': f'Sauvegarde créée: {filename}',
                'filename': filename,
                'path': str(final_path),
                'size': size,
                'type': backup_type
            }
            
            # ===== UPLOAD VERS LE CLOUD =====
            if upload_cloud and CLOUD_AVAILABLE and result['success']:
                try:
                    print(f"☁️ Upload vers Google Drive...")
                    cloud_result = cloud_storage.upload_file(final_path, filename)
                    
                    if cloud_result.get('success', False):
                        # Mettre à jour la base avec l'info cloud
                        db.execute_query("""
                            UPDATE sauvegardes 
                            SET cloud_envoyee = TRUE 
                            WHERE nom_fichier = %s
                        """, (filename,))
                        result['cloud'] = cloud_result
                        print(f"✅ Upload cloud terminé")
                    else:
                        print(f"⚠️ Upload cloud échoué: {cloud_result.get('message', 'Erreur inconnue')}")
                        result['cloud'] = cloud_result
                    
                except Exception as e:
                    logger.error(f"Erreur upload cloud: {e}")
                    result['cloud'] = {'success': False, 'message': str(e)}
                    print(f"❌ Erreur upload cloud: {e}")
            
            return result
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde: {e}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}',
                'filename': None
            }
    
    def _compress_file(self, filepath: Path) -> Optional[Path]:
        """Compresse un fichier en ZIP"""
        try:
            zip_path = filepath.with_suffix('.zip')
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(filepath, filepath.name)
            return zip_path
        except Exception as e:
            logger.error(f"Erreur compression: {e}")
            return None
    
    def _save_backup_record(self, filename: str, backup_type: str, 
                           size: int, etat: str, error_msg: Optional[str]):
        """Enregistre la sauvegarde dans la base"""
        try:
            db.execute_query("""
                INSERT INTO sauvegardes (nom_fichier, type, taille_bytes, etat, message_erreur, date_creation)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (filename, backup_type, size, etat, error_msg, datetime.datetime.now()))
        except Exception as e:
            logger.error(f"Erreur enregistrement sauvegarde: {e}")
    
    def get_backups(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Récupère la liste des sauvegardes"""
        try:
            result = db.execute_query("""
                SELECT id, nom_fichier, type, taille_bytes, date_creation, etat, message_erreur, cloud_envoyee
                FROM sauvegardes
                ORDER BY date_creation DESC
                LIMIT %s
            """, (limit,))
            
            return [dict(row) for row in result] if result else []
            
        except Exception as e:
            logger.error(f"Erreur récupération sauvegardes: {e}")
            return []
    
    def delete_backup(self, backup_id: int) -> bool:
        """Supprime une sauvegarde de la base et du disque"""
        try:
            # Récupérer le nom du fichier
            result = db.execute_one(
                "SELECT nom_fichier FROM sauvegardes WHERE id = %s",
                (backup_id,)
            )
            
            if not result:
                return False
            
            filename = result['nom_fichier']
            
            # Supprimer le fichier du disque
            for backup_dir in [self.daily_dir, self.weekly_dir, self.monthly_dir, self.incremental_dir]:
                for ext in ['', '.zip']:
                    filepath = backup_dir / f"{filename}{ext}"
                    if filepath.exists():
                        os.remove(filepath)
                        logger.info(f"Fichier supprimé: {filepath}")
            
            # Supprimer de la base
            db.execute_query("DELETE FROM sauvegardes WHERE id = %s", (backup_id,))
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur suppression sauvegarde: {e}")
            return False
    
    def restore_backup(self, backup_id: int) -> Dict[str, Any]:
        """Restaure une sauvegarde"""
        try:
            # Récupérer le nom du fichier
            result = db.execute_one(
                "SELECT nom_fichier FROM sauvegardes WHERE id = %s",
                (backup_id,)
            )
            
            if not result:
                return {'success': False, 'message': 'Sauvegarde non trouvée'}
            
            filename = result['nom_fichier']
            
            # Chercher le fichier
            filepath = None
            for backup_dir in [self.daily_dir, self.weekly_dir, self.monthly_dir, self.incremental_dir]:
                for ext in ['', '.zip']:
                    path = backup_dir / f"{filename}{ext}"
                    if path.exists():
                        filepath = path
                        break
                if filepath:
                    break
            
            if not filepath:
                return {'success': False, 'message': 'Fichier de sauvegarde non trouvé'}
            
            # Si c'est un ZIP, décompresser
            if filepath.suffix == '.zip':
                import tempfile
                temp_dir = tempfile.mkdtemp()
                with zipfile.ZipFile(filepath, 'r') as zipf:
                    zipf.extractall(temp_dir)
                    sql_file = Path(temp_dir) / filename
            else:
                sql_file = filepath
            
            # Restaurer
            db_config = self.config.DB_CONFIG  # CHANGÉ : self.config
            
            cmd = [
                'psql',
                '-h', db_config['host'],
                '-p', str(db_config['port']),
                '-U', db_config['user'],
                '-d', db_config['dbname'],
                '-f', str(sql_file)
            ]
            
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
                text=True
            )
            
            # Nettoyer le dossier temporaire
            if filepath.suffix == '.zip':
                shutil.rmtree(temp_dir)
            
            if result.returncode != 0:
                return {
                    'success': False,
                    'message': f'Erreur restauration: {result.stderr}'
                }
            
            # Mettre à jour la date de restauration
            db.execute_query("""
                UPDATE sauvegardes SET date_restauration = %s WHERE id = %s
            """, (datetime.datetime.now(), backup_id))
            
            return {
                'success': True,
                'message': 'Restauration réussie !'
            }
            
        except Exception as e:
            logger.error(f"Erreur restauration: {e}")
            return {'success': False, 'message': f'Erreur: {str(e)}'}


# Instance globale
backup_manager = BackupManager()