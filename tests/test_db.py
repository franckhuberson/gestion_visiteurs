"""Tests de la configuration de la base de donnees.

Les tests unitaires ne se connectent pas a PostgreSQL par defaut. Pour lancer
la verification reelle, definissez ``RUN_DB_INTEGRATION=1`` dans l'environnement.
"""
import os
import unittest

from src.database.connexion import DatabaseConnection


class TestDatabaseConfiguration(unittest.TestCase):
    def test_default_configuration_is_complete(self):
        config = DatabaseConnection().db_config
        self.assertTrue(config["host"])
        self.assertTrue(config["dbname"])
        self.assertTrue(config["user"])
        self.assertIsInstance(config["port"], int)

    @unittest.skipUnless(
        os.getenv("RUN_DB_INTEGRATION") == "1",
        "Test PostgreSQL actif uniquement avec RUN_DB_INTEGRATION=1",
    )
    def test_postgresql_connection(self):
        self.assertTrue(DatabaseConnection().test_connection())
