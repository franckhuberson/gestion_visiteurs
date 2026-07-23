"""
Test d'upload vers Google Drive Shared Drive
"""
import os
from pathlib import Path
from datetime import datetime  # Ajout de l'import manquant
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ['https://www.googleapis.com/auth/drive']
creds_path = Path('data/credentials.json')
shared_drive_id = "1VsAWQ7qbaIa2Bdh4I1-pq8D6ufS6ewVi"

print("🔍 Test d'upload vers Google Drive...")

# Vérifier que le fichier credentials existe
if not creds_path.exists():
    print(f"❌ Fichier credentials.json introuvable : {creds_path.absolute()}")
    exit(1)

try:
    # Authentifier
    creds = service_account.Credentials.from_service_account_file(
        str(creds_path),
        scopes=SCOPES
    )
    print("✅ Authentification réussie")

    # Créer le service
    service = build('drive', 'v3', credentials=creds)
    print("✅ Service Google Drive créé")

    # Créer un fichier test
    test_file = Path('test.txt')
    test_file.write_text(f'Test upload - {datetime.now()}')
    print(f"✅ Fichier test créé : {test_file}")

    # Upload
    media = MediaFileUpload(str(test_file), mimetype='text/plain')
    file_metadata = {
        'name': 'test.txt',
        'parents': [shared_drive_id],
        'driveId': shared_drive_id,
    }

    print(f"📤 Upload vers le Shared Drive {shared_drive_id}...")

    file = service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id, name, webViewLink',
        supportsAllDrives=True
    ).execute()

    print(f"✅ Upload réussi !")
    print(f"   ID: {file.get('id')}")
    print(f"   Nom: {file.get('name')}")
    print(f"   Lien: {file.get('webViewLink')}")

    # Nettoyer
    test_file.unlink()
    print("🧹 Fichier test supprimé")

except Exception as e:
    print(f"❌ Erreur: {e}")