"""
Key Management Module - Automatic Key Generation
Generates and stores encryption key for SQLCipher database
"""
import os
import secrets
import logging
import subprocess
from pathlib import Path

log = logging.getLogger(__name__)

def get_key_file_path():
    """Retourne le chemin du fichier de clé dans AppData"""
    # Utiliser le même dossier que la base de données
    from back import get_app_data_dir
    app_dir = get_app_data_dir()
    return os.path.join(app_dir, ".encryption_key")

def generate_key():
    """Génère une clé aléatoire sécurisée"""
    # Générer 32 bytes (256 bits) de données aléatoires sécurisées
    return secrets.token_hex(32)

def save_key(key: str):
    """Sauvegarde la clé dans un fichier caché"""
    key_file = get_key_file_path()
    try:
        with open(key_file, 'w') as f:
            f.write(key)
        
        # Rendre le fichier caché sur Windows
        if os.name == 'nt':
            try:
                subprocess.run(['attrib', '+H', key_file], check=False, capture_output=True)
            except (subprocess.SubprocessError, OSError) as e:
                log.warning(f"Impossible de masquer le fichier de clé: {e}")
        
        return True
    except (OSError, IOError) as e:
        log.error(f"Erreur sauvegarde clé: {e}")
        return False

def load_key():
    """Charge la clé depuis le fichier, ou la génère si inexistante"""
    key_file = get_key_file_path()
    
    # Si la clé existe, la charger
    if os.path.exists(key_file):
        try:
            with open(key_file, 'r') as f:
                key = f.read().strip()
                if key:  # Vérifier que ce n'est pas vide
                    return key
        except (OSError, IOError) as e:
            log.error(f"Erreur lecture clé: {e}")
    
    # Sinon, générer une nouvelle clé
    print("Génération d'une nouvelle clé de chiffrement...")
    new_key = generate_key()
    if save_key(new_key):
        print(f"Clé sauvegardée dans: {key_file}")
        return new_key
    else:
        raise Exception("Impossible de sauvegarder la clé de chiffrement")

def get_encryption_key():
    """
    Point d'entrée principal: retourne la clé de chiffrement
    Génère automatiquement si nécessaire
    """
    return load_key()

def backup_key(backup_path: str = None):
    """
    Crée une copie de sauvegarde de la clé
    Utile pour prévenir la perte de données
    """
    key_file = get_key_file_path()
    if not os.path.exists(key_file):
        return False
    
    if backup_path is None:
        # Backup par défaut dans Documents
        docs = os.path.join(os.path.expanduser("~"), "Documents")
        backup_path = os.path.join(docs, "EFinance_Key_Backup.txt")
    
    try:
        import shutil
        shutil.copy2(key_file, backup_path)
        print(f"Clé sauvegardée dans: {backup_path}")
        return True
    except (OSError, IOError) as e:
        log.error(f"Erreur backup clé: {e}")
        return False
