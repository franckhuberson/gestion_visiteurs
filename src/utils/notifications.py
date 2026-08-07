"""
Module de notifications automatiques
Email + WhatsApp Business
"""
import os
import logging
from datetime import datetime
import webbrowser
import urllib.parse

from src.database.connexion import db
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class NotificationService:
    """Service de notifications automatiques"""
    
    # L'indicatif est 225 (sans le reste du numéro)
    WHATSAPP_INDICATIF = '225'
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    
    @staticmethod
    def format_whatsapp_number(phone: str) -> str:
        """
        Formate un numéro de téléphone pour WhatsApp
        
        Règles:
        - Nettoie le numéro (garde uniquement les chiffres)
        - Si le numéro a 10 chiffres, enlève les 2 premiers
        - Ajoute l'indicatif 225
        """
        # Garder uniquement les chiffres
        digits = ''.join(filter(str.isdigit, phone))
        
        if not digits:
            return phone
        
        print(f"📱 Numéro reçu: {phone} → chiffres: {digits}")
        
        # Si le numéro a 10 chiffres, on garde les 8 derniers
        if len(digits) == 10:
            digits = digits[2:]  # Enlève les 2 premiers chiffres (ex: 07 → 49000009)
            print(f"📱 Numéro 10 chiffres, après suppression des 2 premiers: {digits}")
        
        # Si le numéro commence par 0, on l'enlève
        if digits.startswith('0'):
            digits = digits[1:]
            print(f"📱 Après suppression du 0: {digits}")
        
        # Ajouter l'indicatif 225 (uniquement 225, pas le numéro complet)
        if not digits.startswith('225'):
            formatted = '225' + digits
        else:
            formatted = digits
        
        print(f"📱 Numéro final WhatsApp: {formatted}")
        return formatted
    
    @staticmethod
    def _get_welcome_message(client_data: dict) -> str:
        """Génère le message de bienvenue (identique pour email et WhatsApp)"""
        prenom = client_data.get('prenom', 'Client')
        nom = client_data.get('nom', '')
        nom_complet = f"{prenom} {nom}".strip()
        entreprise = "SIGB-CI"
        
        message = f"""Bonjour {nom_complet},

Nous vous remercions pour votre visite chez {entreprise} - Société Immobilière & Gestion de Biens.

Votre inscription a bien été enregistrée. Notre équipe reste à votre disposition.

📋 Nos expertises:
   • Construction
   • Gestion de biens
   • Location & Vente
   • Aménagement foncier
   • Entretien

📞 Contact: (+225) 0595813391 / 0160817803 / 2723584403
📧 Email: {NotificationService.SMTP_USER}
🌐 Site: www.sigb-ci.com

À très bientôt,
L'équipe {entreprise}"""
        
        return message
    
    @staticmethod
    def _get_demande_message(client_data: dict, demande_data: dict) -> str:
        """Génère le message de confirmation de demande (identique pour email et WhatsApp)"""
        prenom = client_data.get('prenom', 'Client')
        nom = client_data.get('nom', '')
        nom_complet = f"{prenom} {nom}".strip()
        type_demande = demande_data.get('type_demande', 'Achat')
        entreprise = "SIGB-CI"
        
        message = f"""Bonjour {nom_complet},

Nous avons bien reçu votre demande de type "{type_demande}".

📋 Résumé:
   • Type: {type_demande}
   • Date: {datetime.now().strftime('%d/%m/%Y à %H:%M')}
   • Statut: En attente de traitement

📋 Nos expertises:
   • Construction
   • Gestion de biens
   • Location & Vente
   • Aménagement foncier
   • Entretien

📞 Contact: (+225) 0595813391 / 0160817803 / 2723584403
📧 Email: {NotificationService.SMTP_USER}
🌐 Site: www.sigb-ci.com

L'équipe {entreprise}"""
        
        return message
    
    @staticmethod
    def send_welcome_email(client_data: dict) -> bool:
        email = client_data.get('email')
        if not email:
            print(f"❌ Pas d'email pour {client_data.get('prenom')} {client_data.get('nom')}")
            return False
        
        sujet = "🏢 Bienvenue chez SIGB-CI"
        message = NotificationService._get_welcome_message(client_data)
        
        return NotificationService._send_email(email, sujet, message)
    
    @staticmethod
    def send_demande_email(client_data: dict, demande_data: dict) -> bool:
        email = client_data.get('email')
        if not email:
            return False
        
        type_demande = demande_data.get('type_demande', 'Achat')
        sujet = f"📋 Confirmation de votre demande - {type_demande}"
        message = NotificationService._get_demande_message(client_data, demande_data)
        
        return NotificationService._send_email(email, sujet, message)
    
    @staticmethod
    def send_welcome_whatsapp(client_data: dict) -> bool:
        telephone = client_data.get('telephone')
        if not telephone:
            print(f"❌ Pas de téléphone pour {client_data.get('prenom')} {client_data.get('nom')}")
            return False
        
        # Utiliser le même message que l'email (sans le sujet)
        message = NotificationService._get_welcome_message(client_data)
        
        return NotificationService._send_whatsapp(telephone, message)
    
    @staticmethod
    def send_demande_whatsapp(client_data: dict, demande_data: dict) -> bool:
        telephone = client_data.get('telephone')
        if not telephone:
            print(f"❌ Pas de téléphone pour {client_data.get('prenom')} {client_data.get('nom')}")
            return False
        
        # Utiliser le même message que l'email (sans le sujet)
        message = NotificationService._get_demande_message(client_data, demande_data)
        
        return NotificationService._send_whatsapp(telephone, message)
    
    @staticmethod
    def _send_email(email: str, subject: str, message: str) -> bool:
        """
        Envoie un email en utilisant le port 465 (SSL) pour une compatibilité Gmail maximale
        """
        try:
            if not NotificationService.SMTP_USER or not NotificationService.SMTP_PASSWORD:
                print(f"📧 [SIMULATION] Email envoyé à {email}")
                print(f"   Sujet: {subject}")
                print(f"   Message: {message[:200]}...")
                return True
            
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = NotificationService.SMTP_USER
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(message, 'plain'))
            
            # === CORRECTION ULTIME : Utilisation du port 465 avec SMTP_SSL ===
            # Ce protocole contourne les blocages de pare-feu et les restrictions Gmail
            server = smtplib.SMTP_SSL(NotificationService.SMTP_HOST, 465)
            server.login(NotificationService.SMTP_USER, NotificationService.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            # ================================================================
            
            print(f"✅ Email envoyé avec succès à {email}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur envoi email vers {email}: {e}")
            return False
    
    @staticmethod
    def _send_whatsapp(telephone: str, message: str) -> bool:
        """
        Envoie un message WhatsApp au numéro du client
        """
        try:
            # Nettoyer le numéro
            phone = telephone.replace(' ', '').replace('-', '').replace('+', '')
            
            print(f"📱 Numéro brut: {phone}")
            
            # Récupérer les chiffres uniquement
            digits = ''.join(filter(str.isdigit, phone))
            
            if not digits:
                print(f"❌ Numéro invalide (pas de chiffres): {phone}")
                return False
            
            # Si le numéro a 10 chiffres, enlever les 2 premiers
            if len(digits) == 10:
                digits = digits[2:]  # Enlève les 2 premiers chiffres
                print(f"📱 Numéro 10 chiffres, après suppression des 2 premiers: {digits}")
            
            # Si le numéro commence par 0, enlever le 0
            if digits.startswith('0'):
                digits = digits[1:]
                print(f"📱 Après suppression du 0: {digits}")
            
            # Ajouter l'indicatif 225 (uniquement 225, pas le numéro complet)
            if not digits.startswith('225'):
                final_phone = '225' + digits
            else:
                final_phone = digits
            
            print(f"📱 Numéro final WhatsApp: {final_phone}")
            
            # Vérification : numéro doit faire au moins 10 chiffres
            if len(final_phone) < 10:
                print(f"❌ Numéro final invalide (trop court): {final_phone}")
                return False
            
            # Encoder le message pour URL
            encoded_message = urllib.parse.quote(message)
            
            # Utiliser l'API WhatsApp
            url = f"https://api.whatsapp.com/send?phone={final_phone}&text={encoded_message}"
            
            print(f"🔗 URL WhatsApp: {url}")
            print(f"📱 Numéro client: {telephone} → {final_phone}")
            print(f"💬 Message: {message[:100]}...")
            
            # Ouvrir WhatsApp
            webbrowser.open(url)
            
            print(f"✅ WhatsApp ouvert avec succès")
            return True
            
        except Exception as e:
            print(f"❌ Erreur envoi WhatsApp: {e}")
            return False


def send_client_welcome(client_data: dict):
    """Envoie les notifications de bienvenue"""
    try:
        if client_data.get('email'):
            NotificationService.send_welcome_email(client_data)
        if client_data.get('telephone'):
            NotificationService.send_welcome_whatsapp(client_data)
    except Exception as e:
        print(f"❌ Erreur envoi notifications bienvenue: {e}")


def send_demande_notification(client_data: dict, demande_data: dict):
    """Envoie les notifications pour une demande"""
    try:
        if client_data.get('email'):
            NotificationService.send_demande_email(client_data, demande_data)
        if client_data.get('telephone'):
            NotificationService.send_demande_whatsapp(client_data, demande_data)
    except Exception as e:
        print(f"❌ Erreur envoi notifications demande: {e}")