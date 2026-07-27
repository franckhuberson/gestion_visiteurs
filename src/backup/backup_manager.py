"""
Gestionnaire de sauvegardes - SIGB-CI
Sauvegarde manuelle et automatique de la base de donnees
"""
import os
import subprocess
import datetime
import shutil
import zipfile
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any, List
import logging

# Forcer l'encodage UTF-8 pour la console Windows
import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

from src.database.connexion import db
from src.utils.config import AppConfig

try:
    from src.backup.cloud_storage import cloud_storage
    CLOUD_AVAILABLE = True
except ImportError:
    CLOUD_AVAILABLE = False
    print("[WARN] cloud_storage non disponible")

logger = logging.getLogger(__name__)


class BackupManager:
    """Gestionnaire de sauvegardes PostgreSQL"""
    
    def __init__(self):
        self.config = AppConfig()
        
        self.backup_dir = self.config.PATHS['backups']
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        self.daily_dir = self.backup_dir / 'daily'
        self.weekly_dir = self.backup_dir / 'weekly'
        self.monthly_dir = self.backup_dir / 'monthly'
        self.incremental_dir = self.backup_dir / 'incremental'
        
        for d in [self.daily_dir, self.weekly_dir, self.monthly_dir, self.incremental_dir]:
            d.mkdir(parents=True, exist_ok=True)
    
    def create_backup(self, backup_type: str = 'quotidienne', upload_cloud: bool = True) -> Dict[str, Any]:
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"sigb_backup_{backup_type}_{timestamp}.sql"
            
            dest_dir = {
                'quotidienne': self.daily_dir,
                'hebdomadaire': self.weekly_dir,
                'mensuelle': self.monthly_dir,
                'incrementale': self.incremental_dir
            }.get(backup_type, self.daily_dir)
            
            filepath = dest_dir / filename
            
            # Recuperer la configuration de la base de donnees
            db_config = self.config.DB_CONFIG
            
            print("[INFO] Sauvegarde DB avec:")
            print(f"   Hote: {db_config['host']}")
            print(f"   Port: {db_config['port']}")
            print(f"   Base: {db_config['dbname']}")
            print(f"   Utilisateur: {db_config['user']}")
            
            # Utiliser la variable d'environnement PGPASSWORD
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            cmd = [
                'pg_dump',
                '-h', db_config['host'],
                '-p', str(db_config['port']),
                '-U', db_config['user'],
                '-d', db_config['dbname'],
                '-F', 'p',
                '-v'
            ]
            
            print(f"[DEBUG] Commande: {' '.join(cmd)}")
            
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
                print(f"[ERREUR] pg_dump: {error_msg}")
                self._save_backup_record(filename, backup_type, 0, 'echec', error_msg)
                return {
                    'success': False,
                    'message': f'Erreur pg_dump: {error_msg}',
                    'filename': filename
                }
            
            print(f"[SUCCES] Sauvegarde DB creee: {filepath}")
            
            zip_path = self._compress_file(filepath)
            
            if zip_path:
                os.remove(filepath)
                final_path = zip_path
                size = os.path.getsize(zip_path)
            else:
                final_path = filepath
                size = os.path.getsize(filepath)
            
            self._save_backup_record(filename, backup_type, size, 'succes', None)
            
            logger.info(f"[SUCCES] Sauvegarde creee: {filename} ({size} bytes)")
            
            result = {
                'success': True,
                'message': f'Sauvegarde creee: {filename}',
                'filename': filename,
                'path': str(final_path),
                'size': size,
                'type': backup_type
            }
            
            if upload_cloud and CLOUD_AVAILABLE and result['success']:
                try:
                    print("[INFO] Upload vers Google Drive...")
                    cloud_result = cloud_storage.upload_file(final_path, filename)
                    
                    if cloud_result.get('success', False):
                        db.execute_query("""
                            UPDATE sauvegardes 
                            SET cloud_envoyee = TRUE 
                            WHERE nom_fichier = %s
                        """, (filename,))
                        result['cloud'] = cloud_result
                        print("[SUCCES] Upload cloud termine")
                    else:
                        print(f"[ERREUR] Upload cloud echoue: {cloud_result.get('message', 'Erreur inconnue')}")
                        result['cloud'] = cloud_result
                    
                except Exception as e:
                    logger.error(f"Erreur upload cloud: {e}")
                    result['cloud'] = {'success': False, 'message': str(e)}
                    print(f"[ERREUR] Upload cloud: {e}")
            
            return result
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde: {e}")
            print(f"[ERREUR] Sauvegarde: {e}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}',
                'filename': None
            }
    
    def _compress_file(self, filepath: Path) -> Optional[Path]:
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
        try:
            db.execute_query("""
                INSERT INTO sauvegardes (nom_fichier, type, taille_bytes, etat, message_erreur, date_creation)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (filename, backup_type, size, etat, error_msg, datetime.datetime.now()))
        except Exception as e:
            logger.error(f"Erreur enregistrement sauvegarde: {e}")
    
    def get_backups(self, limit: int = 50) -> List[Dict[str, Any]]:
        try:
            result = db.execute_query("""
                SELECT id, nom_fichier, type, taille_bytes, date_creation, etat, message_erreur, cloud_envoyee
                FROM sauvegardes
                ORDER BY date_creation DESC
                LIMIT %s
            """, (limit,))
            
            return [dict(row) for row in result] if result else []
            
        except Exception as e:
            logger.error(f"Erreur recuperation sauvegardes: {e}")
            return []
    
    def delete_backup(self, backup_id: int) -> bool:
        try:
            result = db.execute_one(
                "SELECT nom_fichier FROM sauvegardes WHERE id = %s",
                (backup_id,)
            )
            
            if not result:
                return False
            
            filename = result['nom_fichier']
            
            for backup_dir in [self.daily_dir, self.weekly_dir, self.monthly_dir, self.incremental_dir]:
                for ext in ['', '.zip']:
                    filepath = backup_dir / f"{filename}{ext}"
                    if filepath.exists():
                        os.remove(filepath)
                        logger.info(f"Fichier supprime: {filepath}")
            
            db.execute_query("DELETE FROM sauvegardes WHERE id = %s", (backup_id,))
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur suppression sauvegarde: {e}")
            return False
    
    def restore_backup(self, backup_id: int) -> Dict[str, Any]:
        try:
            result = db.execute_one(
                "SELECT nom_fichier FROM sauvegardes WHERE id = %s",
                (backup_id,)
            )
            
            if not result:
                return {'success': False, 'message': 'Sauvegarde non trouvee'}
            
            filename = result['nom_fichier']
            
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
                return {'success': False, 'message': 'Fichier de sauvegarde non trouve'}
            
            if filepath.suffix == '.zip':
                temp_dir = tempfile.mkdtemp()
                with zipfile.ZipFile(filepath, 'r') as zipf:
                    zipf.extractall(temp_dir)
                    sql_file = Path(temp_dir) / filename
            else:
                sql_file = filepath
            
            db_config = self.config.DB_CONFIG
            
            env = os.environ.copy()
            env['PGPASSWORD'] = db_config['password']
            
            cmd = [
                'psql',
                '-h', db_config['host'],
                '-p', str(db_config['port']),
                '-U', db_config['user'],
                '-d', db_config['dbname'],
                '-f', str(sql_file)
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
                text=True
            )
            
            if filepath.suffix == '.zip':
                shutil.rmtree(temp_dir)
            
            if result.returncode != 0:
                return {
                    'success': False,
                    'message': f'Erreur restauration: {result.stderr}'
                }
            
            db.execute_query("""
                UPDATE sauvegardes SET date_restauration = %s WHERE id = %s
            """, (datetime.datetime.now(), backup_id))
            
            return {
                'success': True,
                'message': 'Restauration reussie !'
            }
            
        except Exception as e:
            logger.error(f"Erreur restauration: {e}")
            return {'success': False, 'message': f'Erreur: {str(e)}'}


backup_manager = BackupManager()