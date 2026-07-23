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
        self.config_file = Path(__file__).parent.parent.parent / "config.json"
        self.setup_file = Path(__file__).parent.parent.parent / ".setup_done"
    
    def is_first_run(self) -> bool:
        """
        Vérifie si c'est le premier lancement
        
        Returns:
            bool: True si premier lancement, False sinon
        """
        # Méthode 1 : Vérifier si le fichier .setup_done existe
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
            # Créer un fichier de marqueur
            with open(self.setup_file, 'w', encoding='utf-8') as f:
                f.write(f"Setup completed on {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Mettre à jour la config
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                config = {}
            
            config['admin_configured'] = True
            config['setup_date'] = __import__('datetime').datetime.now().isoformat()
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
                
            return True
        except Exception as e:
            print(f"Erreur lors du marquage de la configuration: {e}")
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
            print(f"Erreur lors de la réinitialisation: {e}")
            return False


first_run = FirstRunDetector()