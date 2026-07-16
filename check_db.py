"""
Script pour vérifier la structure de la base de données
"""
import os
import sys

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.database.connexion import db

def check_table_structure():
    """Vérifie la structure de la table utilisateurs"""
    try:
        print("\n" + "=" * 60)
        print("📊 VÉRIFICATION DE LA BASE DE DONNÉES")
        print("=" * 60)
        
        # 1. Vérifier les tables disponibles
        print("\n📋 Tables disponibles:")
        print("-" * 40)
        tables = db.execute_query("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        if tables:
            for table in tables:
                print(f"   📁 {table['table_name']}")
        else:
            print("   ⚠️ Aucune table trouvée")
        
        # 2. Vérifier la table utilisateurs
        print("\n" + "=" * 60)
        print("🔍 Structure de la table 'utilisateurs'")
        print("=" * 60)
        
        columns = db.execute_query("""
            SELECT 
                column_name, 
                data_type, 
                is_nullable,
                column_default
            FROM information_schema.columns 
            WHERE table_name = 'utilisateurs'
            ORDER BY ordinal_position
        """)
        
        if columns:
            print(f"\n{'Colonne':<25} {'Type':<20} {'Nullable':<10} {'Défaut':<20}")
            print("-" * 75)
            for col in columns:
                default = col.get('column_default', '') or ''
                print(f"{col['column_name']:<25} {col['data_type']:<20} {col['is_nullable']:<10} {default[:20]:<20}")
            
            # 3. Trouver la colonne du mot de passe
            password_columns = [c for c in columns if 'password' in c['column_name'].lower() or 'mot' in c['column_name'].lower()]
            
            print("\n" + "=" * 60)
            print("🔑 COLONNE DU MOT DE PASSE")
            print("=" * 60)
            
            if password_columns:
                for col in password_columns:
                    print(f"   ✅ {col['column_name']} (Type: {col['data_type']})")
                print(f"\n👉 Utilisez: '{password_columns[0]['column_name']}' dans vos requêtes SQL")
            else:
                print("   ⚠️ Aucune colonne de mot de passe trouvée !")
                print("   Vérifiez les colonnes disponibles ci-dessus.")
            
            # 4. Afficher un exemple de données
            print("\n" + "=" * 60)
            print("👥 Exemple d'utilisateurs (5 premiers)")
            print("=" * 60)
            
            users = db.execute_query("""
                SELECT id, nom, prenom, email 
                FROM utilisateurs 
                LIMIT 5
            """)
            
            if users:
                print(f"\n{'ID':<5} {'Nom':<20} {'Prénom':<20} {'Email':<30}")
                print("-" * 75)
                for user in users:
                    print(f"{user['id']:<5} {user['nom']:<20} {user['prenom']:<20} {user['email']:<30}")
            else:
                print("   ⚠️ Aucun utilisateur trouvé")
                
        else:
            print("   ❌ La table 'utilisateurs' n'existe pas !")
            
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        print("\n💡 Vérifiez votre connexion à la base de données.")

if __name__ == "__main__":
    check_table_structure()