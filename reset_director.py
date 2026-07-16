"""
Réinitialisation du compte Directeur
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.database.connexion import db
from src.security.hashing import hash_password

def reset_director():
    print("=" * 60)
    print("🔐 RÉINITIALISATION DU COMPTE DIRECTEUR")
    print("=" * 60)
    
    # Nouveau mot de passe
    password = "Admin123!"
    hashed = hash_password(password)
    
    # Supprimer l'ancien compte Directeur
    db.execute_query("DELETE FROM utilisateurs WHERE role = 'directeur'")
    
    # Créer le nouveau compte
    db.execute_query("""
        INSERT INTO utilisateurs (nom, email, mot_de_passe_hash, role, actif, doit_changer_mdp)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, ('Directeur SIGB-CI', 'directeur@agence.ci', hashed, 'directeur', True, True))
    
    print("\n✅ Compte Directeur recréé avec succès !")
    print(f"📧 Email: directeur@agence.ci")
    print(f"🔑 Mot de passe: {password}")
    print("⚠️  Changez ce mot de passe à la première connexion")
    
    # Vérifier
    result = db.execute_one("SELECT id, nom, email, role FROM utilisateurs WHERE role = 'directeur'")
    if result:
        print(f"\n✅ Vérification:")
        print(f"   ID: {result['id']}")
        print(f"   Nom: {result['nom']}")
        print(f"   Email: {result['email']}")
        print(f"   Rôle: {result['role']}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    reset_director()