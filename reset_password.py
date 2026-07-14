"""
Script pour réinitialiser le mot de passe du Directeur
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.database.connexion import db
from src.security.hashing import hash_password

def reset_director_password():
    print("=" * 60)
    print("🔐 RÉINITIALISATION DU MOT DE PASSE DIRECTEUR")
    print("=" * 60)
    
    # Nouveau mot de passe
    new_password = "Admin123!"
    hashed = hash_password(new_password)
    
    # Insérer le nouveau directeur
    sql = """
        INSERT INTO utilisateurs (nom, email, mot_de_passe_hash, role, actif, doit_changer_mdp)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    
    try:
        db.execute_query(sql, ('Directeur SIGB-CI', 'directeur@agence.ci', hashed, 'directeur', True, True))
        print("✅ Compte Directeur créé avec succès !")
        print(f"📧 Email: directeur@agence.ci")
        print(f"🔑 Mot de passe: {new_password}")
        print("⚠️  Changez ce mot de passe à la première connexion")
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    # Vérifier
    result = db.execute_one("SELECT id, nom, email, role FROM utilisateurs WHERE email = 'directeur@agence.ci'")
    if result:
        print(f"\n✅ Vérification: Compte trouvé")
        print(f"   ID: {result['id']}")
        print(f"   Nom: {result['nom']}")
        print(f"   Email: {result['email']}")
        print(f"   Rôle: {result['role']}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    reset_director_password()