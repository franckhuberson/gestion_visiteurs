"""
Module de chiffrement des données
"""
import os
import base64
from pathlib import Path
from dotenv import load_dotenv
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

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
    
    return Fernet(CRYPTO_KEY.encode())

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