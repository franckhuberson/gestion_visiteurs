"""
Module de hachage des mots de passe avec bcrypt
"""
import bcrypt
import logging

logger = logging.getLogger(__name__)

def hash_password(password: str) -> str:
    """
    Hache un mot de passe avec bcrypt
    
    Args:
        password: Mot de passe en clair
        
    Returns:
        str: Mot de passe haché
    """
    try:
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    except Exception as e:
        logger.error(f"Erreur lors du hachage du mot de passe: {e}")
        raise

def verify_password(password: str, hashed: str) -> bool:
    """
    Vérifie un mot de passe par rapport à son hash
    
    Args:
        password: Mot de passe en clair
        hashed: Hash stocké en base de données
        
    Returns:
        bool: True si le mot de passe correspond
    """
    try:
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed.encode('utf-8')
        )
    except Exception as e:
        logger.error(f"Erreur lors de la vérification du mot de passe: {e}")
        return False