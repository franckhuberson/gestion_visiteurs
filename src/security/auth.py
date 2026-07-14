"""
Module d'authentification - Gestion des utilisateurs et des sessions
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging
import pyotp

# Imports relatifs (point pour le dossier courant)
from .hashing import hash_password, verify_password
from ..database.connexion import db
from ..utils.logger import AuditLogger
from ..utils.config import AppConfig

logger = logging.getLogger(__name__)

class User:
    """Représente un utilisateur connecté"""
    def __init__(self, data: Dict[str, Any]):
        self.id = data['id']
        self.nom = data['nom']
        self.email = data['email']
        self.role = data['role']
        self.actif = data['actif']
        self.deux_fa_active = data.get('deux_fa_active', False)
        self.deux_fa_secret = data.get('deux_fa_secret')
        self.doit_changer_mdp = data.get('doit_changer_mdp', True)
        self.date_derniere_connexion = data.get('date_derniere_connexion')
        self.is_authenticated = False
        self.login_time = None
    
    def is_directeur(self) -> bool:
        return self.role == 'directeur'
    
    def is_agent(self) -> bool:
        return self.role in ('agent', 'directeur')
    
    def is_secretaire(self) -> bool:
        return self.role == 'secretaire'
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'nom': self.nom,
            'email': self.email,
            'role': self.role,
            'actif': self.actif,
            'deux_fa_active': self.deux_fa_active,
            'doit_changer_mdp': self.doit_changer_mdp
        }

class AuthManager:
    """Gestionnaire d'authentification"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._current_user = None
        return cls._instance
    
    @property
    def current_user(self) -> Optional[User]:
        """Retourne l'utilisateur actuellement connecté"""
        return self._current_user
    
    def login(self, email: str, password: str, totp_code: str = None) -> Dict[str, Any]: # type: ignore
        """
        Authentifie un utilisateur
        
        Args:
            email: Email de l'utilisateur
            password: Mot de passe
            totp_code: Code 2FA (si activé)
            
        Returns:
            Dict: Résultat de l'authentification
        """
        try:
            # Récupérer l'utilisateur
            user_data = db.execute_one(
                "SELECT * FROM utilisateurs WHERE email = %s",
                (email,)
            )
            
            if not user_data:
                return {'success': False, 'message': 'Email ou mot de passe incorrect'}
            
            # Vérifier si le compte est actif
            if not user_data['actif']:
                return {'success': False, 'message': 'Compte désactivé. Contactez le Directeur'}
            
            # Vérifier le mot de passe
            if not verify_password(password, user_data['mot_de_passe_hash']):
                return {'success': False, 'message': 'Email ou mot de passe incorrect'}
            
            # Vérifier 2FA
            if user_data['deux_fa_active']:
                if not totp_code:
                    return {
                        'success': False, 
                        'message': 'Code 2FA requis',
                        'requires_2fa': True
                    }
                
                # Vérifier le code TOTP
                totp = pyotp.TOTP(user_data['deux_fa_secret'])
                if not totp.verify(totp_code):
                    return {'success': False, 'message': 'Code 2FA invalide'}
            
            # Créer l'objet utilisateur
            user = User(user_data)
            user.is_authenticated = True
            user.login_time = datetime.now() # type: ignore
            
            # Mettre à jour la date de dernière connexion
            db.execute_query(
                "UPDATE utilisateurs SET date_derniere_connexion = %s WHERE id = %s",
                (datetime.now(), user.id)
            )
            
            self._current_user = user
            
            # Journaliser la connexion
            AuditLogger.log_action(
                user.id,
                'CONNEXION',
                f"Connexion réussie depuis IP: locale",
                '127.0.0.1'
            )
            
            return {
                'success': True,
                'message': 'Connexion réussie',
                'user': user.to_dict(),
                'requires_password_change': user.doit_changer_mdp
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de l'authentification: {e}")
            return {'success': False, 'message': f'Erreur technique: {str(e)}'}
    
    def logout(self) -> bool:
        """Déconnecte l'utilisateur"""
        if self._current_user:
            AuditLogger.log_action(
                self._current_user.id,
                'DECONNEXION',
                'Déconnexion',
                '127.0.0.1'
            )
            self._current_user = None
            return True
        return False
    
    def change_password(self, user_id: int, new_password: str) -> bool:
        """
        Change le mot de passe d'un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            new_password: Nouveau mot de passe
            
        Returns:
            bool: True si le changement a réussi
        """
        try:
            hashed = hash_password(new_password)
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s, doit_changer_mdp = FALSE, date_derniere_modification_mdp = %s WHERE id = %s",
                (hashed, datetime.now(), user_id)
            )
            
            AuditLogger.log_action(
                user_id,
                'CHANGEMENT_MDP',
                'Changement de mot de passe',
                '127.0.0.1'
            )
            
            return True
        except Exception as e:
            logger.error(f"Erreur lors du changement de mot de passe: {e}")
            return False
    
    def reset_password(self, user_id: int) -> Optional[str]:
        """
        Réinitialise le mot de passe d'un utilisateur (génère un nouveau)
        
        Args:
            user_id: ID de l'utilisateur
            
        Returns:
            Optional[str]: Nouveau mot de passe généré
        """
        try:
            import secrets
            import string
            
            # Générer un mot de passe aléatoire
            alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
            new_password = ''.join(secrets.choice(alphabet) for _ in range(12))
            
            hashed = hash_password(new_password)
            db.execute_query(
                "UPDATE utilisateurs SET mot_de_passe_hash = %s, doit_changer_mdp = TRUE, date_derniere_modification_mdp = %s WHERE id = %s",
                (hashed, datetime.now(), user_id)
            )
            
            AuditLogger.log_action(
                user_id,
                'REINITIALISATION_MDP',
                f'Mot de passe réinitialisé par {self.current_user.email if self.current_user else "Système"}',
                '127.0.0.1'
            )
            
            return new_password
        except Exception as e:
            logger.error(f"Erreur lors de la réinitialisation du mot de passe: {e}")
            return None
    
    def setup_2fa(self, user_id: int) -> Dict[str, Any]:
        """
        Active la double authentification pour un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            
        Returns:
            Dict: Informations pour configurer 2FA
        """
        try:
            # Générer un secret
            secret = pyotp.random_base32()
            
            # Récupérer l'email de l'utilisateur
            user_data = db.execute_one(
                "SELECT email, nom FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            
            if not user_data:
                return {'success': False, 'message': 'Utilisateur non trouvé'}
            
            # Créer l'URI pour l'application d'authentification
            totp = pyotp.TOTP(secret)
            uri = totp.provisioning_uri(
                name=user_data['email'],
                issuer_name="SIGB-CI"
            )
            
            # Activer 2FA dans la base de données
            db.execute_query(
                "UPDATE utilisateurs SET deux_fa_active = TRUE, deux_fa_secret = %s WHERE id = %s",
                (secret, user_id)
            )
            
            AuditLogger.log_action(
                user_id,
                'ACTIVATION_2FA',
                'Double authentification activée',
                '127.0.0.1'
            )
            
            return {
                'success': True,
                'secret': secret,
                'uri': uri,
                'message': '2FA activée avec succès. Scannez le QR code.'
            }
            
        except Exception as e:
            logger.error(f"Erreur lors de l'activation 2FA: {e}")
            return {'success': False, 'message': f'Erreur: {str(e)}'}
    
    def disable_2fa(self, user_id: int) -> bool:
        """
        Désactive la double authentification
        
        Args:
            user_id: ID de l'utilisateur
            
        Returns:
            bool: True si la désactivation a réussi
        """
        try:
            db.execute_query(
                "UPDATE utilisateurs SET deux_fa_active = FALSE, deux_fa_secret = NULL WHERE id = %s",
                (user_id,)
            )
            
            AuditLogger.log_action(
                user_id,
                'DESACTIVATION_2FA',
                'Double authentification désactivée',
                '127.0.0.1'
            )
            
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la désactivation 2FA: {e}")
            return False
    
    def verify_totp(self, user_id: int, code: str) -> bool:
        """
        Vérifie un code TOTP
        
        Args:
            user_id: ID de l'utilisateur
            code: Code à 6 chiffres
            
        Returns:
            bool: True si le code est valide
        """
        try:
            user_data = db.execute_one(
                "SELECT deux_fa_secret FROM utilisateurs WHERE id = %s",
                (user_id,)
            )
            
            if not user_data or not user_data['deux_fa_secret']:
                return False
            
            totp = pyotp.TOTP(user_data['deux_fa_secret'])
            return totp.verify(code)
            
        except Exception as e:
            logger.error(f"Erreur lors de la vérification TOTP: {e}")
            return False
    
    def is_session_valid(self) -> bool:
        """Vérifie si la session est toujours valide"""
        if not self._current_user:
            return False
        
        from utils.config import AppConfig # type: ignore
        
        # Vérifier le timeout
        if self._current_user.login_time:
            timeout = AppConfig.SESSION_TIMEOUT_MINUTES
            if datetime.now() - self._current_user.login_time > timedelta(minutes=timeout):
                self.logout()
                return False
        
        return True
    
    def refresh_session(self):
        """Rafraîchit la session"""
        if self._current_user:
            self._current_user.login_time = datetime.now() # type: ignore


# Instance globale
auth = AuthManager()