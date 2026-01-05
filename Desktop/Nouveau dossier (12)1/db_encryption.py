"""
Database Encryption Module - Alternative Implementation
Uses cryptography.Fernet for AES-256 encryption of the database file
"""
from cryptography.fernet import Fernet
import base64
import os
import shutil
import hashlib
import logging
import glob
import atexit

log = logging.getLogger(__name__)

# File locking pour Windows
try:
    import msvcrt
    HAVE_MSVCRT = True
except ImportError:
    HAVE_MSVCRT = False
    log.warning("msvcrt non disponible - file locking désactivé")

def derive_fernet_key(raw_key: str) -> bytes:
    """
    Convertit la clé hexadécimale en clé Fernet compatible (32 bytes base64)
    """
    # Utiliser SHA256 pour dériver une clé de 32 bytes
    key_bytes = hashlib.sha256(raw_key.encode()).digest()
    # Encoder en base64 pour Fernet
    return base64.urlsafe_b64encode(key_bytes)

def encrypt_database_file(db_path: str, encryption_key: str) -> bool:
    """
    Chiffre le fichier de base de données en place avec file locking
    """
    file_handle = None
    try:
        # Vérifier que le fichier existe
        if not os.path.exists(db_path):
            log.warning(f"Fichier {db_path} n'existe pas")
            return False
        
        # Ouvrir le fichier avec lock (Windows uniquement)
        if HAVE_MSVCRT:
            file_handle = open(db_path, 'rb')
            try:
                msvcrt.locking(file_handle.fileno(), msvcrt.LK_NBLCK, os.path.getsize(db_path))
            except IOError:
                log.error(f"Impossible de verrouiller {db_path} - fichier en cours d'utilisation")
                file_handle.close()
                return False
            data = file_handle.read()
            file_handle.close()
        else:
            # Pas de locking disponible
            with open(db_path, 'rb') as f:
                data = f.read()
        
        # Créer un backup temporaire
        backup_path = db_path + ".tmp_backup"
        with open(backup_path, 'wb') as f:
            f.write(data)
        
        # Chiffrer
        fernet_key = derive_fernet_key(encryption_key)
        fernet = Fernet(fernet_key)
        encrypted_data = fernet.encrypt(data)
        
        # Écrire le fichier chiffré
        with open(db_path, 'wb') as f:
            # Ajouter un marqueur pour identifier les fichiers chiffrés
            f.write(b'ENCRYPTED_DB_V1:')
            f.write(encrypted_data)
        
        # Supprimer le backup temporaire
        os.remove(backup_path)
        log.debug(f"Fichier {db_path} chiffré avec succès")
        return True
        
    except Exception as e:
        # Restaurer depuis le backup en cas d'erreur
        backup_path = db_path + ".tmp_backup"
        if os.path.exists(backup_path):
            shutil.copy2(backup_path, db_path)
            os.remove(backup_path)
            log.error(f"Erreur chiffrement (restauré depuis backup): {e}")
        else:
            log.error(f"Erreur chiffrement: {e}")
        return False
    finally:
        # S'assurer que le file handle est fermé
        if file_handle and not file_handle.closed:
            try:
                msvcrt.locking(file_handle.fileno(), msvcrt.LK_UNLCK, os.path.getsize(db_path))
                file_handle.close()
            except (OSError, IOError):
                pass  # Ignorer les erreurs de déverrouillage

def decrypt_database_file(db_path: str, encryption_key: str) -> bool:
    """
    Déchiffre le fichier de base de données en place
    """
    try:
        # Vérifier que le fichier existe
        if not os.path.exists(db_path):
            log.warning(f"Fichier {db_path} n'existe pas")
            return False
        
        # Lire le fichier
        with open(db_path, 'rb') as f:
            data = f.read()
        
        # Vérifier le marqueur
        if not data.startswith(b'ENCRYPTED_DB_V1:'):
            # Le fichier n'est pas chiffré, rien à faire
            log.debug(f"Fichier {db_path} déjà déchiffré")
            return True
        
        # Retirer le marqueur
        encrypted_data = data[16:]  # len('ENCRYPTED_DB_V1:') = 16
        
        # Déchiffrer
        fernet_key = derive_fernet_key(encryption_key)
        fernet = Fernet(fernet_key)
        decrypted_data = fernet.decrypt(encrypted_data)
        
        # Écrire le fichier déchiffré
        with open(db_path, 'wb') as f:
            f.write(decrypted_data)
        
        log.debug(f"Fichier {db_path} déchiffré avec succès")
        return True
        
    except Exception as e:
        log.error(f"Erreur déchiffrement: {e}")
        return False

def is_database_encrypted(db_path: str) -> bool:
    """
    Vérifie si un fichier de base de données est chiffré
    """
    try:
        if not os.path.exists(db_path):
            return False
        
        with open(db_path, 'rb') as f:
            header = f.read(16)
        
        return header == b'ENCRYPTED_DB_V1:'
    except (OSError, IOError) as e:
        log.error(f"Erreur vérification chiffrement: {e}")
        return False

def cleanup_temp_backups(db_dir: str = None):
    """
    Nettoie les fichiers .tmp_backup résiduels
    """
    try:
        if db_dir is None:
            from back import get_app_data_dir
            db_dir = get_app_data_dir()
        
        pattern = os.path.join(db_dir, "*.tmp_backup")
        temp_files = glob.glob(pattern)
        
        for temp_file in temp_files:
            try:
                os.remove(temp_file)
                log.info(f"Supprimé fichier temporaire: {temp_file}")
            except OSError as e:
                log.warning(f"Impossible de supprimer {temp_file}: {e}")
    except Exception as e:
        log.error(f"Erreur cleanup temp backups: {e}")

class EncryptedDatabaseManager:
    """
    Gestionnaire de base de données avec chiffrement transparent
    """
    def __init__(self, db_path: str, encryption_key: str):
        self.db_path = db_path
        self.encryption_key = encryption_key
        self.is_encrypted = is_database_encrypted(db_path)
        
        # Cleanup au démarrage
        cleanup_temp_backups(os.path.dirname(db_path))
        
    def ensure_decrypted(self):
        """
        S'assure que la base est déchiffrée pour utilisation
        Retourne True si succès, False sinon
        """
        if self.is_encrypted:
            return decrypt_database_file(self.db_path, self.encryption_key)
        return True
    
    def ensure_encrypted(self):
        """
        S'assure que la base est chiffrée après utilisation
        Retourne True si succès, False sinon
        """
        if not self.is_encrypted:
            # Première fois: chiffrer la base
            success = encrypt_database_file(self.db_path, self.encryption_key)
            if success:
                self.is_encrypted = True
            return success
        else:
            # Déjà chiffrée, re-chiffrer après utilisation
            return encrypt_database_file(self.db_path, self.encryption_key)
    
    def __enter__(self):
        """
        Context manager: déchiffre au début
        """
        if not self.ensure_decrypted():
            raise Exception("Impossible de déchiffrer la base de données")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Context manager: re-chiffre à la fin
        """
        self.ensure_encrypted()
        return False  # Ne pas supprimer les exceptions
