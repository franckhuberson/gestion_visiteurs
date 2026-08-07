"""
Détection du premier lancement
SIGB-CI
"""
import os
import json
from pathlib import Path


class FirstRunDetector:
    """Détecte si l'application est lancée pour la première fois"""
    
    def __init__(self):
        # CORRECTION ICI : Utilisation du dossier AppData (Roaming) de l'utilisateur
        # C'est le seul endroit où l'application peut écrire des fichiers sur le PC du client.
        self.app_data_dir = Path(os.environ.get('APPDATA', os.path.expanduser('~'))) / 'SIGB-CI'
        
        # Créer le dossier s'il n'existe pas
        if not self.app_data_dir.exists():
            self.app_data_dir.mkdir(parents=True, exist_ok=True)
            
        self.config_file = self.app_data_dir / "config.json"
        self.setup_file = self.app_data_dir / ".setup_done"
    
    def is_first_run(self) -> bool:
        """
        Vérifie si c'est le premier lancement
        
        Returns:
            bool: True si premier lancement, False sinon
        """
        # Méthode 1 : Vérifier si le fichier .setup_done existe dans AppData
        if self.setup_file.exists():
            return False
        
        # Méthode 2 : Vérifier si la config contient un admin
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    
                # Vérifier si un admin a déjà été configuré
                if config.get('admin_configured', False):
                    return False
            except:
                pass
        
        return True
    
    def mark_setup_done(self):
        """Marque que la configuration est terminée"""
        try:
            # Créer un fichier de marqueur dans AppData
            with open(self.setup_file, 'w', encoding='utf-8') as f:
                f.write(f"Setup completed on {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Mettre à jour la config dans AppData
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                config = {}
            
            config['admin_configured'] = True
            config['setup_date'] = __import__('datetime').datetime.now().isoformat()
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
                
            print(f"✅ Configuration marquée comme terminée dans {self.setup_file}")
            return True
        except Exception as e:
            print(f"❌ Erreur lors du marquage de la configuration: {e}")
            return False
    
    def reset(self):
        """Réinitialise l'état de configuration (pour tests)"""
        try:
            if self.setup_file.exists():
                self.setup_file.unlink()
            
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                config['admin_configured'] = False
                if 'setup_date' in config:
                    del config['setup_date']
                
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
                    
            return True
        except Exception as e:
            print(f"❌ Erreur lors de la réinitialisation: {e}")
            return False


first_run = FirstRunDetector()