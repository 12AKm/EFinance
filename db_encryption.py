"""
Database Encryption Module - Alternative Implementation
Uses cryptography.Fernet for AES-256 encryption of the database file
"""
from cryptography.fernet import Fernet
import base64
import os
import shutil
import hashlib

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
    Chiffre le fichier de base de données en place
    """
    try:
        # Vérifier que le fichier existe
        if not os.path.exists(db_path):
            return False
        
        # Créer un backup temporaire
        backup_path = db_path + ".tmp_backup"
        shutil.copy2(db_path, backup_path)
        
        # Lire le fichier
        with open(db_path, 'rb') as f:
            data = f.read()
        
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
        return True
        
    except Exception as e:
        # Restaurer depuis le backup en cas d'erreur
        if os.path.exists(backup_path):
            shutil.copy2(backup_path, db_path)
            os.remove(backup_path)
        print(f"Erreur chiffrement: {e}")
        return False

def decrypt_database_file(db_path: str, encryption_key: str) -> bool:
    """
    Déchiffre le fichier de base de données en place
    """
    try:
        # Vérifier que le fichier existe
        if not os.path.exists(db_path):
            return False
        
        # Lire le fichier
        with open(db_path, 'rb') as f:
            data = f.read()
        
        # Vérifier le marqueur
        if not data.startswith(b'ENCRYPTED_DB_V1:'):
            # Le fichier n'est pas chiffré, rien à faire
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
        
        return True
        
    except Exception as e:
        print(f"Erreur déchiffrement: {e}")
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
    except:
        return False

class EncryptedDatabaseManager:
    """
    Gestionnaire de base de données avec chiffrement transparent
    """
    def __init__(self, db_path: str, encryption_key: str):
        self.db_path = db_path
        self.encryption_key = encryption_key
        self.is_encrypted = is_database_encrypted(db_path)
        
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
