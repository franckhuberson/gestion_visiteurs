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
    
    WHATSAPP_NUMBER = os.getenv('WHATSAPP_NUMBER', '2250700000000')
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    
    @staticmethod
    def send_welcome_email(client_data: dict) -> bool:
        email = client_data.get('email')
        if not email:
            print(f"❌ Pas d'email pour {client_data.get('prenom')} {client_data.get('nom')}")
            return False
        
        nom = client_data.get('nom', 'Client')
        prenom = client_data.get('prenom', '')
        entreprise = "SIGB-CI"
        
        sujet = f"🏢 Bienvenue chez {entreprise}"
        message = f"""
Bonjour {prenom} {nom},

Nous vous remercions pour votre visite chez {entreprise} - Agence Immobilière.

Votre inscription a bien été enregistrée. Notre équipe reste à votre disposition.

📞 Contact: {NotificationService.WHATSAPP_NUMBER}
📧 Email: {NotificationService.SMTP_USER}

À très bientôt,
L'équipe {entreprise}
        """
        
        return NotificationService._send_email(email, sujet, message)
    
    @staticmethod
    def send_demande_email(client_data: dict, demande_data: dict) -> bool:
        email = client_data.get('email')
        if not email:
            return False
        
        nom = client_data.get('nom', 'Client')
        prenom = client_data.get('prenom', '')
        type_demande = demande_data.get('type_demande', 'Achat')
        entreprise = "SIGB-CI"
        
        sujet = f"📋 Confirmation de votre demande - {type_demande}"
        message = f"""
Bonjour {prenom} {nom},

Nous avons bien reçu votre demande de type "{type_demande}".

📋 Résumé:
   - Type: {type_demande}
   - Date: {datetime.now().strftime('%d/%m/%Y à %H:%M')}
   - Statut: En attente de traitement

📞 Contact: {NotificationService.WHATSAPP_NUMBER}
📧 Email: {NotificationService.SMTP_USER}

L'équipe {entreprise}
        """
        
        return NotificationService._send_email(email, sujet, message)
    
    @staticmethod
    def send_welcome_whatsapp(client_data: dict) -> bool:
        telephone = client_data.get('telephone')
        if not telephone:
            print(f"❌ Pas de téléphone pour {client_data.get('prenom')} {client_data.get('nom')}")
            return False
        
        prenom = client_data.get('prenom', 'Client')
        entreprise = "SIGB-CI"
        message = f"Bienvenue {prenom} chez {entreprise} ! Votre inscription est validée."
        
        return NotificationService._send_whatsapp(telephone, message)
    
    @staticmethod
    def send_demande_whatsapp(client_data: dict, demande_data: dict) -> bool:
        telephone = client_data.get('telephone')
        if not telephone:
            print(f"❌ Pas de téléphone pour {client_data.get('prenom')} {client_data.get('nom')}")
            return False
        
        prenom = client_data.get('prenom', 'Client')
        type_demande = demande_data.get('type_demande', 'Achat')
        entreprise = "SIGB-CI"
        message = f"{prenom}, votre demande de {type_demande} a été enregistrée chez {entreprise}."
        
        return NotificationService._send_whatsapp(telephone, message)
    
    @staticmethod
    def _send_email(email: str, subject: str, message: str) -> bool:
        try:
            if not NotificationService.SMTP_USER or not NotificationService.SMTP_PASSWORD:
                print(f"📧 [SIMULATION] Email envoyé à {email}")
                print(f"   Sujet: {subject}")
                return True
            
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = NotificationService.SMTP_USER
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP(NotificationService.SMTP_HOST, NotificationService.SMTP_PORT)
            server.starttls()
            server.login(NotificationService.SMTP_USER, NotificationService.SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email envoyé à {email}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur envoi email: {e}")
            return False
    
    @staticmethod
    def _send_whatsapp(telephone: str, message: str) -> bool:
        """
        Envoie un message WhatsApp au numéro du client
        Utilise l'API WhatsApp (api.whatsapp.com) pour plus de fiabilité
        """
        try:
            # Nettoyer le numéro (supprimer espaces, tirets, +)
            phone = telephone.replace(' ', '').replace('-', '').replace('+', '')
            
            print(f"📱 Numéro brut: {phone}")
            
            # Si le numéro commence par 0, enlever le 0
            if phone.startswith('0'):
                phone = phone[1:]
                print(f"📱 Après suppression du 0: {phone}")
            
            # Ajouter l'indicatif 225 si pas présent
            if not phone.startswith('225'):
                phone = '225' + phone
                print(f"📱 Avec indicatif 225: {phone}")
            
            # Vérification : numéro doit faire au moins 10 chiffres
            if len(phone) < 10:
                print(f"❌ Numéro invalide (trop court): {phone}")
                return False
            
            # Encoder le message pour URL
            encoded_message = urllib.parse.quote(message)
            
            # Utiliser l'API WhatsApp (plus fiable que wa.me)
            url = f"https://api.whatsapp.com/send?phone={phone}&text={encoded_message}"
            
            print(f"🔗 URL WhatsApp: {url}")
            print(f"📱 Numéro client: {telephone} → {phone}")
            print(f"💬 Message: {message}")
            
            # Ouvrir WhatsApp
            webbrowser.open(url)
            
            print(f"✅ WhatsApp ouvert avec succès")
            return True
            
        except Exception as e:
            print(f"❌ Erreur envoi WhatsApp: {e}")
            return False


def send_client_welcome(client_data: dict):
    try:
        if client_data.get('email'):
            NotificationService.send_welcome_email(client_data)
        if client_data.get('telephone'):
            NotificationService.send_welcome_whatsapp(client_data)
    except Exception as e:
        print(f"❌ Erreur: {e}")


def send_demande_notification(client_data: dict, demande_data: dict):
    try:
        if client_data.get('email'):
            NotificationService.send_demande_email(client_data, demande_data)
        if client_data.get('telephone'):
            NotificationService.send_demande_whatsapp(client_data, demande_data)
    except Exception as e:
        print(f"❌ Erreur: {e}")