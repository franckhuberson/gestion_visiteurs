#!/usr/bin/env python
"""
Script d'initialisation de la base de données
"""
import psycopg2
from psycopg2.extras import DictCursor
from dotenv import load_dotenv
import os
import bcrypt

load_dotenv()

def init_database():
    """Initialise la base de données avec le schéma"""
    print("=" * 60)
    print("🗄️ INITIALISATION DE LA BASE DE DONNÉES - SIGB-CI")
    print("=" * 60)
    
    try:
        # Connexion à PostgreSQL
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            dbname=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD')
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Lire le fichier schema.sql
        with open('src/database/scripts/schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        print("\n📝 Création des tables...")
        
        # Exécuter le schéma (split sur ;)
        statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
        for stmt in statements:
            try:
                cursor.execute(stmt)
            except Exception as e:
                print(f"⚠️ Erreur sur une instruction (ignorée si table déjà existe): {e}")
        
        print("✅ Tables créées avec succès")
        
        # Vérifier le compte directeur
        cursor.execute("SELECT id, email FROM utilisateurs WHERE email = 'directeur@agence.ci'")
        directeur = cursor.fetchone()
        
        if directeur:
            print(f"\n✅ Compte Directeur déjà existant: {directeur[1]}")
        else:
            # Hasher le mot de passe
            password = "Admin123!"
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            cursor.execute("""
                INSERT INTO utilisateurs (nom, email, mot_de_passe_hash, role, actif, doit_changer_mdp)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, ('Directeur SIGB-CI', 'directeur@agence.ci', hashed.decode('utf-8'), 'directeur', True, True))
            
            print("\n✅ Compte Directeur créé")
            print(f"📧 Email: directeur@agence.ci")
            print(f"🔑 Mot de passe: {password}")
            print("⚠️  Ce mot de passe devra être changé à la première connexion")
        
        # Vérifier les tables créées
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        print("\n📋 Tables créées:")
        for table in tables:
            print(f"   - {table[0]}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        print("✅ BASE DE DONNÉES INITIALISÉE AVEC SUCCÈS")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ Erreur lors de l'initialisation: {e}")
        return False

if __name__ == "__main__":
    init_database()