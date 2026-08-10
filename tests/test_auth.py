"""
Test du module d'authentification
"""
import sys
import os
import unittest

# Ajouter le dossier parent au chemin
sys.path.insert(0, os.path.dirname(__file__))

# Imports depuis src
from src.security.auth import auth
from src.security.hashing import hash_password, verify_password
from src.database.connexion import db


class TestPasswordHashing(unittest.TestCase):
    def test_hash_can_be_verified(self):
        password = "Test123!"
        hashed = hash_password(password)
        self.assertNotEqual(password, hashed)
        self.assertTrue(verify_password(password, hashed))

    def test_wrong_password_is_rejected(self):
        hashed = hash_password("Test123!")
        self.assertFalse(verify_password("WrongPassword", hashed))

def test_auth():
    print("=" * 60)
    print("🔐 TEST D'AUTHENTIFICATION")
    print("=" * 60)
    
    # 1. Tester le hachage
    print("\n1️⃣ Test de hachage...")
    password = "Test123!"
    hashed = hash_password(password)
    print(f"   Mot de passe: {password}")
    print(f"   Hash: {hashed[:30]}...")
    
    result = verify_password(password, hashed)
    print(f"   Vérification: {'✅ Réussie' if result else '❌ Échouée'}")
    
    # 2. Tester la connexion avec le compte directeur
    print("\n2️⃣ Test de connexion Directeur...")
    
    # Vérifier que le compte directeur existe
    directeur = db.execute_one(
        "SELECT id, email, mot_de_passe_hash FROM utilisateurs WHERE email = 'directeur@agence.ci'"
    )
    
    if directeur:
        print(f"   ✅ Compte Directeur trouvé: {directeur['email']}")
        
        # Tester la connexion
        result = auth.login("directeur@agence.ci", "Admin123!")
        print(f"   Résultat: {'✅ Connexion réussie' if result['success'] else '❌ Échec'}")
        
        if result['success']:
            print(f"   👤 Utilisateur: {result['user']['nom']}")
            print(f"   📧 Email: {result['user']['email']}")
            print(f"   🔑 Rôle: {result['user']['role']}")
            print(f"   🔐 2FA: {'Activée' if result['user']['deux_fa_active'] else 'Désactivée'}")
            print(f"   🔄 Doit changer mot de passe: {result['user']['doit_changer_mdp']}")
            
            # Se déconnecter
            auth.logout()
            print("   👋 Déconnexion effectuée")
    else:
        print("   ❌ Compte Directeur non trouvé")
    
    # 3. Tester avec un mauvais mot de passe
    print("\n3️⃣ Test avec mauvais mot de passe...")
    result = auth.login("directeur@agence.ci", "WrongPassword")
    print(f"   Résultat: {'✅ Connexion réussie' if result['success'] else '❌ Échec (normal)'}")
    
    print("\n" + "=" * 60)
    print("✅ Tests d'authentification terminés")
    print("=" * 60)

if __name__ == "__main__":
    test_auth()
