"""
Service de sauvegarde cloud - Google Drive (OAuth)
- Gestion automatique du rafraîchissement du token
- Vérification systématique avant chaque upload
"""
import os
import pickle
import sys
import time
from pathlib import Path
from typing import Optional, Dict, Any

# Forcer l'encodage UTF-8 pour la console Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/drive.file']


class GoogleDriveStorage:
    """Gestionnaire de sauvegarde Google Drive avec auto-refresh et retry"""
    
    def __init__(self):
        self.service = None
        self.folder_id = None
        self.creds = None
        
        # Création automatique du dossier data si absent
        self.data_dir = Path('data')
        if not self.data_dir.exists():
            self.data_dir.mkdir(parents=True, exist_ok=True)
            
        self.creds_path = self.data_dir / 'credentials.json'
        self.token_path = self.data_dir / 'token.pickle'
        
        self.authenticate()
    
    def authenticate(self):
        """Authentifie et gère automatiquement le rafraîchissement du token"""
        try:
            if not self.creds_path.exists():
                print("=" * 60)
                print("[ERREUR] FICHIER credentials.json MANQUANT")
                print("=" * 60)
                print(f"\n[INFO] Le fichier doit être placé ici:")
                print(f"   {self.creds_path.absolute()}")
                print("\n[INFO] Instructions:")
                print("   1. Allez sur https://console.cloud.google.com/")
                print("   2. API et services -> Identifiants")
                print("   3. Créez un ID client OAuth 2.0 (Application de bureau)")
                print("   4. Téléchargez la clé JSON")
                print("   5. Renommez en credentials.json")
                print("   6. Placez-le dans le dossier data/")
                print("=" * 60)
                return False
            
            # Charger les tokens existants
            if self.token_path.exists():
                try:
                    with open(self.token_path, 'rb') as token:
                        self.creds = pickle.load(token)
                except Exception:
                    self.token_path.unlink(missing_ok=True)
                    self.creds = None
            
            # Auto-refresh du token
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    try:
                        print("[INFO] Token expiré. Rafraîchissement automatique...")
                        self.creds.refresh(Request())
                        print("[SUCCES] Token rafraîchi.")
                    except Exception as refresh_error:
                        print(f"[INFO] Échec rafraîchissement ({refresh_error}). Réauthentification nécessaire.")
                        self.token_path.unlink(missing_ok=True)
                        self.creds = None
                
                if not self.creds or not self.creds.valid:
                    print("[INFO] Authentification initiale via navigateur...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.creds_path), SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                    print("[SUCCES] Authentification terminée.")
                
                with open(self.token_path, 'wb') as token:
                    pickle.dump(self.creds, token)
            
            self.service = build('drive', 'v3', credentials=self.creds)
            self.folder_id = self.create_or_get_folder()
            
            print("[SUCCES] Google Drive connecté avec succès (OAuth)")
            return True
            
        except Exception as e:
            print(f"[ERREUR] Authentification: {e}")
            return False
    
    def create_or_get_folder(self) -> Optional[str]:
        """Crée ou récupère le dossier de sauvegarde 'SIGB-CI_Backups'"""
        try:
            results = self.service.files().list(
                q="name='SIGB-CI_Backups' and mimeType='application/vnd.google-apps.folder' and trashed=false",
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            
            if folders:
                print(f"[INFO] Dossier trouvé: SIGB-CI_Backups")
                return folders[0]['id']
            
            file_metadata = {
                'name': 'SIGB-CI_Backups',
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()
            
            folder_id = folder.get('id')
            print(f"[INFO] Dossier créé: SIGB-CI_Backups")
            return folder_id
            
        except Exception as e:
            print(f"[ERREUR] Création dossier: {e}")
            return None
    
    def upload_file(self, filepath: Path, filename: str) -> Dict[str, Any]:
        """Upload un fichier avec gestion d'erreur réseau et 3 tentatives"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # === VÉRIFICATION DE SÉCURITÉ AVANT CHAQUE TENTATIVE ===
                if not self.creds_path.exists():
                    return {
                        'success': False, 
                        'message': 'Fichier credentials.json manquant dans le dossier data/. Veuillez le placer manuellement.'
                    }
                
                if not self.service or not self.creds or not self.creds.valid:
                    print("[INFO] Service non authentifié détecté. Lancement de l'authentification...")
                    self.authenticate()  # Force une ré-authentification complète
                    
                    # Si après authentification le service est toujours None
                    if not self.service:
                        return {'success': False, 'message': 'Impossible de se connecter à Google Drive. Vérifiez le fichier credentials.json'}
                
                # Vérifier le token avant upload (dernière vérification)
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    try:
                        print("[INFO] Token expiré, rafraîchissement automatique...")
                        self.creds.refresh(Request())
                    except Exception:
                        pass
                # ========================================================

                media = MediaFileUpload(
                    str(filepath),
                    mimetype='application/zip',
                    resumable=True
                )
                
                file_metadata = {
                    'name': filename,
                    'parents': [self.folder_id]
                }
                
                try:
                    file = self.service.files().create(
                        body=file_metadata,
                        media_body=media,
                        fields='id, name, webViewLink, size'
                    ).execute()
                    
                    print(f"[SUCCES] Fichier uploadé: {filename}")
                    return {
                        'success': True,
                        'message': 'Fichier uploadé avec succès',
                        'file_id': file.get('id'),
                        'name': file.get('name'),
                        'link': file.get('webViewLink')
                    }
                    
                except HttpError as e:
                    if e.resp.status == 401:
                        print("[INFO] Erreur 401. Suppression du token corrompu et réauthentification...")
                        # Supprimer le token corrompu
                        if self.token_path.exists():
                            self.token_path.unlink(missing_ok=True)
                        
                        # Forcer une nouvelle authentification
                        self.authenticate()
                        
                        # Si l'authentification a échoué, on arrête
                        if not self.service:
                            return {'success': False, 'message': 'Erreur d\'authentification Google Drive. Vérifiez vos identifiants.'}
                        
                        continue  # On réessaye immédiatement avec le nouveau token
                    else:
                        raise e
                        
            except (ConnectionError, TimeoutError, Exception) as e:
                # Erreur réseau (comme RemoteDisconnected)
                print(f"[AVERTISSEMENT] Tentative {attempt + 1}/{max_retries} échouée: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)  # Attendre 2 secondes avant de réessayer
                    continue
                else:
                    print(f"[ERREUR] Échec définitif après {max_retries} tentatives.")
                    return {'success': False, 'message': str(e)}
        
        return {'success': False, 'message': 'Échec inconnu après retry'}
    
    def list_backups(self, limit: int = 20) -> list:
        try:
            if not self.service:
                return []
            
            results = self.service.files().list(
                q=f"'{self.folder_id}' in parents and mimeType='application/zip' and trashed=false",
                fields="files(id, name, size, modifiedTime, webViewLink)",
                orderBy="modifiedTime desc",
                pageSize=limit
            ).execute()
            
            backups = []
            for file in results.get('files', []):
                backups.append({
                    'id': file['id'],
                    'name': file['name'],
                    'size': int(file.get('size', 0)),
                    'modified': file.get('modifiedTime'),
                    'link': file.get('webViewLink')
                })
            
            return backups
            
        except Exception as e:
            print(f"[ERREUR] Liste: {e}")
            return []
    
    def download_file(self, file_id: str, destination: Path) -> bool:
        try:
            if not self.service:
                return False
            
            request = self.service.files().get_media(fileId=file_id)
            
            with open(destination, 'wb') as f:
                downloader = request.execute()
                f.write(downloader)
            
            print(f"[SUCCES] Fichier téléchargé: {destination}")
            return True
            
        except Exception as e:
            print(f"[ERREUR] Téléchargement: {e}")
            return False


cloud_storage = GoogleDriveStorage()