-- ============================================================
-- SCHEMA COMPLET - SIGB-CI Gestion des Visiteurs
-- ============================================================

-- Supprimer les tables si elles existent (pour réinitialisation)
DROP TABLE IF EXISTS logs_audit CASCADE;
DROP TABLE IF EXISTS sauvegardes CASCADE;
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS demandes CASCADE;
DROP TABLE IF EXISTS visiteurs CASCADE;
DROP TABLE IF EXISTS utilisateurs CASCADE;

-- ============================================================
-- TABLE : utilisateurs
-- ============================================================
CREATE TABLE utilisateurs (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    mot_de_passe_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('secretaire', 'agent', 'directeur')),
    deux_fa_active BOOLEAN DEFAULT FALSE,
    deux_fa_secret TEXT,
    actif BOOLEAN DEFAULT TRUE,
    doit_changer_mdp BOOLEAN DEFAULT TRUE,
    date_creation TIMESTAMP DEFAULT NOW(),
    date_derniere_connexion TIMESTAMP,
    date_derniere_modification_mdp TIMESTAMP DEFAULT NOW()
);

-- ============================================================
-- TABLE : visiteurs
-- ============================================================
CREATE TABLE visiteurs (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(255),
    telephone VARCHAR(20),
    type_piece VARCHAR(50) CHECK (type_piece IN ('CNI', 'Passeport', 'Permis', 'Autre')),
    numero_piece VARCHAR(50) NOT NULL,
    piece_identite_chiffree TEXT,
    date_arrivee TIMESTAMP DEFAULT NOW(),
    date_depart TIMESTAMP,
    secretaire_id INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    agent_id INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    notes TEXT
);

-- ============================================================
-- TABLE : demandes
-- ============================================================
CREATE TABLE demandes (
    id SERIAL PRIMARY KEY,
    visiteur_id INTEGER REFERENCES visiteurs(id) ON DELETE CASCADE,
    type_demande VARCHAR(50) CHECK (type_demande IN ('Achat', 'Location', 'Estimation', 'Autre')),
    description TEXT,
    date_creation TIMESTAMP DEFAULT NOW(),
    statut VARCHAR(20) DEFAULT 'en_attente' CHECK (statut IN ('en_attente', 'en_cours', 'traite', 'cloture')),
    agent_id INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    date_traitement TIMESTAMP,
    commentaires TEXT,
    priorite INTEGER DEFAULT 1 CHECK (priorite BETWEEN 1 AND 5)
);

-- ============================================================
-- TABLE : messages
-- ============================================================
CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    visiteur_id INTEGER REFERENCES visiteurs(id) ON DELETE CASCADE,
    expediteur_id INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    contenu TEXT NOT NULL,
    date_envoi TIMESTAMP DEFAULT NOW(),
    lu BOOLEAN DEFAULT FALSE,
    type VARCHAR(20) DEFAULT 'email' CHECK (type IN ('email', 'sms', 'interne'))
);

-- ============================================================
-- TABLE : logs_audit
-- ============================================================
CREATE TABLE logs_audit (
    id SERIAL PRIMARY KEY,
    utilisateur_id INTEGER REFERENCES utilisateurs(id) ON DELETE SET NULL,
    action VARCHAR(255) NOT NULL,
    details TEXT,
    ip_adresse VARCHAR(50),
    date_action TIMESTAMP DEFAULT NOW()
);

-- ============================================================
-- TABLE : sauvegardes
-- ============================================================
CREATE TABLE sauvegardes (
    id SERIAL PRIMARY KEY,
    nom_fichier VARCHAR(255) NOT NULL,
    type VARCHAR(20) CHECK (type IN ('quotidienne', 'hebdomadaire', 'mensuelle', 'incrementale')),
    taille_bytes BIGINT,
    date_creation TIMESTAMP DEFAULT NOW(),
    etat VARCHAR(20) CHECK (etat IN ('succes', 'echec')),
    message_erreur TEXT,
    cloud_envoyee BOOLEAN DEFAULT FALSE,
    chemin_local VARCHAR(500),
    chemin_cloud VARCHAR(500),
    date_restauration TIMESTAMP
);

-- ============================================================
-- INDEX pour optimiser les performances
-- ============================================================
CREATE INDEX idx_visiteurs_date_arrivee ON visiteurs(date_arrivee);
CREATE INDEX idx_visiteurs_email ON visiteurs(email);
CREATE INDEX idx_visiteurs_telephone ON visiteurs(telephone);
CREATE INDEX idx_demandes_statut ON demandes(statut);
CREATE INDEX idx_demandes_date_creation ON demandes(date_creation);
CREATE INDEX idx_demandes_agent_id ON demandes(agent_id);
CREATE INDEX idx_logs_date_action ON logs_audit(date_action);
CREATE INDEX idx_logs_utilisateur_id ON logs_audit(utilisateur_id);
CREATE INDEX idx_messages_visiteur_id ON messages(visiteur_id);
CREATE INDEX idx_messages_date_envoi ON messages(date_envoi);
CREATE INDEX idx_utilisateurs_role ON utilisateurs(role);
CREATE INDEX idx_utilisateurs_actif ON utilisateurs(actif);

-- ============================================================
-- FONCTION : mettre à jour date_traitement automatiquement
-- ============================================================
CREATE OR REPLACE FUNCTION update_date_traitement()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.statut = 'en_cours' AND OLD.statut != 'en_cours' THEN
        NEW.date_traitement = NOW();
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_update_date_traitement
BEFORE UPDATE ON demandes
FOR EACH ROW
EXECUTE FUNCTION update_date_traitement();

-- ============================================================
-- INSERTION DU COMPTE DIRECTEUR PAR DÉFAUT
-- ============================================================
INSERT INTO utilisateurs (
    nom, 
    email, 
    mot_de_passe_hash, 
    role, 
    actif, 
    doit_changer_mdp
) VALUES (
    'Directeur SIGB-CI', 
    'directeur@agence.ci', 
    'CHANGE_ME_FIRST_LOGIN', 
    'directeur', 
    TRUE, 
    TRUE
);