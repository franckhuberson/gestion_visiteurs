"""
Module de chiffrement des données
"""
import os
import base64
from pathlib import Path

# Import avec gestion d'erreur
try:
    from dotenv import load_dotenv
except ImportError:
    print("⚠️ python-dotenv non installé. Installez avec: pip install python-dotenv")
    # Fonction vide si non installé
    def load_dotenv():
        return None

from cryptography.fernet import Fernet

# Charger les variables d'environnement
load_dotenv()

# Clé de chiffrement
CRYPTO_KEY = os.getenv('CRYPTO_KEY')


def get_cipher():
    """Retourne un objet Fernet pour le chiffrement"""
    if not CRYPTO_KEY:
        # Générer une clé si elle n'existe pas
        key = Fernet.generate_key()
        print(f"⚠️ Clé de chiffrement générée: {key.decode()}")
        print("Ajoutez cette clé dans votre fichier .env: CRYPTO_KEY=" + key.decode())
        return Fernet(key)
    
    # Vérifier que la clé a le bon format
    try:
        Fernet(CRYPTO_KEY.encode())
        return Fernet(CRYPTO_KEY.encode())
    except Exception as e:
        print(f"❌ Clé Fernet invalide dans .env: {e}")
        print("Génération d'une nouvelle clé...")
        key = Fernet.generate_key()
        print(f"⚠️ Nouvelle clé générée: {key.decode()}")
        print("Ajoutez cette clé dans votre fichier .env: CRYPTO_KEY=" + key.decode())
        return Fernet(key)


def encrypt_image(image_data: bytes) -> str:
    """
    Chiffre une image
    
    Args:
        image_data: Données binaires de l'image
        
    Returns:
        str: Données chiffrées encodées en base64
    """
    cipher = get_cipher()
    encrypted = cipher.encrypt(image_data)
    return base64.b64encode(encrypted).decode('utf-8')


def decrypt_image(encrypted_data: str) -> bytes:
    """
    Déchiffre une image
    
    Args:
        encrypted_data: Données chiffrées encodées en base64
        
    Returns:
        bytes: Données binaires de l'image
    """
    cipher = get_cipher()
    encrypted = base64.b64decode(encrypted_data.encode('utf-8'))
    return cipher.decrypt(encrypted)