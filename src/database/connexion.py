"""
Module de connexion à la base de données PostgreSQL
"""
import psycopg2
from psycopg2 import sql, extensions
from psycopg2.extras import DictCursor
from contextlib import contextmanager
from typing import Dict, Any, Optional, Generator, Tuple
import logging
from pathlib import Path
from dotenv import load_dotenv
import os

# Charger les variables d'environnement (si le fichier existe)
load_dotenv()

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """
    Gestionnaire de connexion à PostgreSQL avec pattern Singleton
    """
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        # CORRECTION ICI : Utilisation d'un mot de passe par défaut pour la production
        self.db_config = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', 5432)),
            'dbname': os.getenv('DB_NAME', 'sigb_visiteurs'),
            'user': os.getenv('DB_USER', 'sigb_admin'),
            # Si la variable d'env est absente, on utilise 'Admin123!' (le même que dans l'installateur)
            'password': os.getenv('DB_PASSWORD', 'Admin123!')
        }
        
        # Valider la configuration
        if not self.db_config['password']:
            logger.warning("⚠️ Mot de passe PostgreSQL non défini dans .env")
    
    def get_connection(self) -> extensions.connection:
        """
        Obtient une connexion à la base de données
        
        Returns:
            extensions.connection: Connexion PostgreSQL
        """
        if self._connection is None or self._connection.closed:
            try:
                self._connection = psycopg2.connect(
                    **self.db_config,
                    cursor_factory=DictCursor,
                    client_encoding='UTF8'
                )
                self._connection.set_session(autocommit=False)
                logger.info("✅ Connexion à PostgreSQL établie avec succès")
            except psycopg2.Error as e:
                logger.error(f"❌ Erreur de connexion à PostgreSQL: {e}")
                raise ConnectionError(f"Impossible de se connecter à la base de données: {e}")
        return self._connection
    
    def close(self):
        """Ferme la connexion à la base de données"""
        if self._connection and not self._connection.closed:
            self._connection.close()
            self._connection = None
            logger.info("🔒 Connexion PostgreSQL fermée")
    
    @contextmanager
    def get_cursor(self, commit: bool = True) -> Generator:
        """
        Contexte pour obtenir un curseur
        
        Args:
            commit: Si True, committe automatiquement
            
        Yields:
            psycopg2.extras.DictCursor: Curseur PostgreSQL
        """
        conn = self.get_connection()
        cursor = conn.cursor(cursor_factory=DictCursor)
        try:
            yield cursor
            if commit:
                conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise
        finally:
            cursor.close()
    
    def execute_query(self, query: str, params: Optional[Tuple] = None, commit: bool = True) -> Optional[Any]:
        """
        Exécute une requête SQL
        
        Args:
            query: Requête SQL
            params: Paramètres pour la requête
            commit: Si True, committe automatiquement
            
        Returns:
            Any: Résultat de la requête
        """
        with self.get_cursor(commit) as cursor:
            cursor.execute(query, params)
            if cursor.description:
                return cursor.fetchall()
            return None
    
    def execute_one(self, query: str, params: Optional[Tuple] = None) -> Optional[Dict[str, Any]]:
        """
        Exécute une requête SQL et retourne un seul résultat
        
        Args:
            query: Requête SQL
            params: Paramètres pour la requête
            
        Returns:
            Optional[Dict[str, Any]]: Résultat ou None
        """
        with self.get_cursor(commit=True) as cursor:
            cursor.execute(query, params)
            if cursor.description:
                row = cursor.fetchone()
                return dict(row) if row else None
            return None
    
    def insert_and_get_id(self, query: str, params: Optional[Tuple] = None) -> int:
        """
        Exécute une requête INSERT et retourne l'ID généré
        
        Args:
            query: Requête SQL INSERT
            params: Paramètres pour la requête
            
        Returns:
            int: ID généré par RETURNING
        """
        with self.get_cursor(commit=True) as cursor:
            cursor.execute(query, params)
            result = cursor.fetchone()
            return result[0] if result else 0

    def test_connection(self) -> bool:
        """
        Teste la connexion à la base de données
        
        Returns:
            bool: True si la connexion est réussie
        """
        try:
            conn = self.get_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Test de connexion échoué: {e}")
            return False


# Instance globale
db = DatabaseConnection()


# Fonctions utilitaires
def query(sql_query: str, params: Optional[Tuple] = None, commit: bool = True) -> Optional[Any]:
    """
    Fonction utilitaire pour exécuter une requête
    
    Args:
        sql_query: Requête SQL
        params: Paramètres pour la requête
        commit: Si True, committe automatiquement
        
    Returns:
        Any: Résultat de la requête
    """
    return db.execute_query(sql_query, params, commit)


def get_one(sql_query: str, params: Optional[Tuple] = None) -> Optional[Dict[str, Any]]:
    """
    Fonction utilitaire pour récupérer un seul résultat
    
    Args:
        sql_query: Requête SQL
        params: Paramètres pour la requête
        
    Returns:
        Optional[Dict[str, Any]]: Résultat ou None
    """
    return db.execute_one(sql_query, params)