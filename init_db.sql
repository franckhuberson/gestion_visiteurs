CREATE USER sigb_admin WITH PASSWORD 'votre_mot_de_passe_super_securise';
CREATE DATABASE sigb_visiteurs OWNER sigb_admin;
GRANT ALL PRIVILEGES ON DATABASE sigb_visiteurs TO sigb_admin;