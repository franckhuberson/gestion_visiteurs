"""
Service de sauvegarde cloud - Google Drive
"""
import os
import pickle
import json
from pathlib import Path
from typing import Optional, Dict, Any
import logging

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

from src.utils.config import AppConfig

logger = logging.getLogger(__name__)

# Scopes Google Drive
SCOPES = ['https://www.googleapis.com/auth/drive.file']


class GoogleDriveStorage:
    """Gestionnaire de sauvegarde Google Drive (compte de service)"""
    
    def __init__(self):
        self.service = None
        self.folder_id = None
        self.creds_path = Path('data/credentials.json')
        
        self.authenticate()
    
    def authenticate(self):
        """Authentifie avec un compte de service"""
        try:
            # Vérifier que le fichier credentials.json existe
            if not self.creds_path.exists():
                print("=" * 60)
                print("❌ FICHIER credentials.json MANQUANT")
                print("=" * 60)
                print(f"\n📁 Le fichier doit être placé ici:")
                print(f"   {self.creds_path.absolute()}")
                print("\n📋 Instructions:")
                print("   1. Allez sur https://console.cloud.google.com/")
                print("   2. API et services → Identifiants")
                print("   3. Créez un compte de service")
                print("   4. Téléchargez la clé JSON")
                print("   5. Renommez en credentials.json")
                print("   6. Placez-le dans le dossier data/")
                print("=" * 60)
                return False
            
            # Utiliser le compte de service
            from google.oauth2 import service_account
            
            self.creds = service_account.Credentials.from_service_account_file(
                str(self.creds_path),
                scopes=SCOPES
            )
            
            # Créer le service Google Drive
            self.service = build('drive', 'v3', credentials=self.creds)
            self.folder_id = self.create_backup_folder()
            
            print("✅ Google Drive connecté avec succès (compte de service)")
            return True
            
        except Exception as e:
            print(f"❌ Erreur authentification Google Drive: {e}")
            return False
    
    def create_backup_folder(self) -> Optional[str]:
        """Crée ou récupère le dossier de sauvegarde"""
        try:
            # Chercher le dossier existant
            results = self.service.files().list(
                q="name='SIGB-CI_Backups' and mimeType='application/vnd.google-apps.folder'",
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            
            if folders:
                folder_id = folders[0]['id']
                print(f"📁 Dossier trouvé: SIGB-CI_Backups")
                return folder_id
            
            # Créer le dossier
            file_metadata = {
                'name': 'SIGB-CI_Backups',
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()
            
            folder_id = folder.get('id')
            print(f"📁 Dossier créé: SIGB-CI_Backups")
            return folder_id
            
        except HttpError as e:
            print(f"❌ Erreur création dossier: {e}")
            return None
    
    def upload_file(self, filepath: Path, filename: str) -> Dict[str, Any]:
        """
        Upload un fichier vers Google Drive
        
        Args:
            filepath: Chemin du fichier local
            filename: Nom du fichier dans le cloud
            
        Returns:
            Dict: Résultat de l'upload
        """
        try:
            if not self.service:
                return {'success': False, 'message': 'Service non authentifié'}
            
            # Supprimer l'ancien fichier s'il existe
            self.delete_old_file(filename)
            
            # Préparer l'upload
            media = MediaFileUpload(
                str(filepath),
                mimetype='application/zip',
                resumable=True
            )
            
            file_metadata = {
                'name': filename,
                'parents': [self.folder_id]
            }
            
            # Upload
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink, size'
            ).execute()
            
            print(f"✅ Fichier uploadé: {filename}")
            
            return {
                'success': True,
                'message': 'Fichier uploadé avec succès',
                'file_id': file.get('id'),
                'name': file.get('name'),
                'link': file.get('webViewLink')
            }
            
        except Exception as e:
            print(f"❌ Erreur upload: {e}")
            return {'success': False, 'message': str(e)}
    
    def delete_old_file(self, filename: str):
        """Supprime un ancien fichier sur Google Drive"""
        try:
            # Chercher le fichier
            results = self.service.files().list(
                q=f"name='{filename}' and '{self.folder_id}' in parents",
                fields="files(id, name)"
            ).execute()
            
            files = results.get('files', [])
            
            for file in files:
                self.service.files().delete(fileId=file['id']).execute()
                print(f"🗑️ Ancien fichier supprimé: {file['name']}")
                
        except Exception as e:
            print(f"⚠️ Erreur suppression ancien fichier: {e}")
    
    def list_backups(self, limit: int = 20) -> list:
        """Liste les sauvegardes sur Google Drive"""
        try:
            if not self.service:
                return []
            
            results = self.service.files().list(
                q=f"'{self.folder_id}' in parents and mimeType='application/zip'",
                fields="files(id, name, size, modifiedTime, webViewLink)",
                orderBy="modifiedTime desc",
                pageSize=limit
            ).execute()
            
            files = results.get('files', [])
            
            backups = []
            for file in files:
                backups.append({
                    'id': file['id'],
                    'name': file['name'],
                    'size': int(file.get('size', 0)),
                    'modified': file.get('modifiedTime'),
                    'link': file.get('webViewLink')
                })
            
            return backups
            
        except Exception as e:
            print(f"❌ Erreur liste backups: {e}")
            return []
    
    def download_file(self, file_id: str, destination: Path) -> bool:
        """
        Télécharge un fichier depuis Google Drive
        
        Args:
            file_id: ID du fichier
            destination: Chemin de destination
            
        Returns:
            bool: True si réussi
        """
        try:
            request = self.service.files().get_media(fileId=file_id)
            
            with open(destination, 'wb') as f:
                downloader = request.execute()
                f.write(downloader)
            
            print(f"✅ Fichier téléchargé: {destination}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur téléchargement: {e}")
            return False


# Instance globale
cloud_storage = GoogleDriveStorage()