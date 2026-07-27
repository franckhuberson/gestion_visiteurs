"""
Service de sauvegarde cloud - Google Drive (OAuth)
"""
import os
import pickle
from pathlib import Path
from typing import Optional, Dict, Any

# Forcer l'encodage UTF-8 pour la console Windows
import sys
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
    """Gestionnaire de sauvegarde Google Drive (OAuth)"""
    
    def __init__(self):
        self.service = None
        self.folder_id = None
        self.creds = None
        self.creds_path = Path('data/credentials.json')
        self.token_path = Path('data/token.pickle')
        
        self.authenticate()
    
    def authenticate(self):
        try:
            if not self.creds_path.exists():
                print("=" * 60)
                print("[ERREUR] FICHIER credentials.json MANQUANT")
                print("=" * 60)
                print(f"\n[INFO] Le fichier doit etre place ici:")
                print(f"   {self.creds_path.absolute()}")
                print("\n[INFO] Instructions:")
                print("   1. Allez sur https://console.cloud.google.com/")
                print("   2. API et services -> Identifiants")
                print("   3. Creez un ID client OAuth 2.0 (Application de bureau)")
                print("   4. Telechargez la cle JSON")
                print("   5. Renommez en credentials.json")
                print("   6. Placez-le dans le dossier data/")
                print("=" * 60)
                return False
            
            # Charger les tokens existants
            if self.token_path.exists():
                with open(self.token_path, 'rb') as token:
                    self.creds = pickle.load(token)
            
            # Si les tokens sont invalides, les rafraichir ou les recreer
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.creds_path), SCOPES
                    )
                    # Le navigateur s'ouvrira pour l'authentification
                    self.creds = flow.run_local_server(port=0)
                
                # Sauvegarder le token pour la prochaine fois
                with open(self.token_path, 'wb') as token:
                    pickle.dump(self.creds, token)
            
            self.service = build('drive', 'v3', credentials=self.creds)
            self.folder_id = self.create_or_get_folder()
            
            print("[SUCCES] Google Drive connecte avec succes (OAuth)")
            return True
            
        except Exception as e:
            print(f"[ERREUR] Authentification: {e}")
            return False
    
    def create_or_get_folder(self) -> Optional[str]:
        """Cree ou recupere le dossier de sauvegarde 'SIGB-CI_Backups'"""
        try:
            results = self.service.files().list(
                q="name='SIGB-CI_Backups' and mimeType='application/vnd.google-apps.folder' and trashed=false",
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            
            if folders:
                print(f"[INFO] Dossier trouve: SIGB-CI_Backups")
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
            print(f"[INFO] Dossier cree: SIGB-CI_Backups")
            return folder_id
            
        except Exception as e:
            print(f"[ERREUR] Creation dossier: {e}")
            return None
    
    def upload_file(self, filepath: Path, filename: str) -> Dict[str, Any]:
        try:
            if not self.service:
                return {'success': False, 'message': 'Service non authentifie'}
            
            if not self.folder_id:
                return {'success': False, 'message': 'Dossier non trouve'}
            
            media = MediaFileUpload(
                str(filepath),
                mimetype='application/zip',
                resumable=True
            )
            
            file_metadata = {
                'name': filename,
                'parents': [self.folder_id]
            }
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink, size'
            ).execute()
            
            print(f"[SUCCES] Fichier uploade: {filename}")
            
            return {
                'success': True,
                'message': 'Fichier uploade avec succes',
                'file_id': file.get('id'),
                'name': file.get('name'),
                'link': file.get('webViewLink')
            }
            
        except HttpError as e:
            error_msg = str(e)
            print(f"[ERREUR] Upload: {error_msg}")
            return {'success': False, 'message': error_msg}
        except Exception as e:
            print(f"[ERREUR] Upload: {e}")
            return {'success': False, 'message': str(e)}
    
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
            request = self.service.files().get_media(fileId=file_id)
            
            with open(destination, 'wb') as f:
                downloader = request.execute()
                f.write(downloader)
            
            print(f"[SUCCES] Fichier telecharge: {destination}")
            return True
            
        except Exception as e:
            print(f"[ERREUR] Telechargement: {e}")
            return False


cloud_storage = GoogleDriveStorage()