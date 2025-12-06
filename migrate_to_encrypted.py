"""
Script de Migration: SQLite → SQLCipher
Chiffre une base de données existante
"""
import os
import sqlite3
import shutil
from datetime import datetime

def migrate_database_to_encrypted():
    """
    Migre la base de données non chiffrée vers une version chiffrée
    """
    print("=" * 60)
    print("MIGRATION: Base de données SQLite → SQLCipher")
    print("=" * 60)
    
    # Importer les modules nécessaires
    try:
        from pysqlcipher3 import dbapi2 as sqlcipher
        print("✅ pysqlcipher3 disponible")
    except ImportError:
        print("❌ ERREUR: pysqlcipher3 non installé")
        print("Exécutez: pip install pysqlcipher3")
        return False
    
    from back import get_app_data_dir
    from key_manager import get_encryption_key, backup_key
    
    # Chemins
    app_dir = get_app_data_dir()
    source_db = os.path.join(app_dir, "finances_eglise.db")
    encrypted_db = os.path.join(app_dir, "finances_eglise_encrypted.db")
    backup_db = os.path.join(app_dir, f"finances_eglise_backup_{datetime.now():%Y%m%d_%H%M%S}.db")
    
    # Vérifier que la base source existe
    if not os.path.exists(source_db):
        print(f"❌ Base de données non trouvée: {source_db}")
        return False
    
    print(f"\n📂 Base source: {source_db}")
    print(f"📂 Base chiffrée: {encrypted_db}")
    print(f"📂 Backup: {backup_db}")
    
    # Étape 1: Backup de la base originale
    print("\n[1/5] Création du backup...")
    try:
        shutil.copy2(source_db, backup_db)
        print(f"✅ Backup créé: {backup_db}")
    except Exception as e:
        print(f"❌ Erreur backup: {e}")
        return False
    
    # Étape 2: Obtenir la clé de chiffrement
    print("\n[2/5] Génération/récupération de la clé...")
    try:
        encryption_key = get_encryption_key()
        print("✅ Clé de chiffrement obtenue")
        
        # Créer également un backup de la clé
        backup_key()
        print("✅ Backup de la clé créé dans Documents")
    except Exception as e:
        print(f"❌ Erreur clé: {e}")
        return False
    
    # Étape 3: Connexion à la base source
    print("\n[3/5] Lecture de la base source...")
    try:
        source_conn = sqlite3.connect(source_db)
        source_conn.row_factory = sqlite3.Row
        
        # Compter les enregistrements
        cursor = source_conn.cursor()
        counts = {}
        for table in ['revenus', 'depenses', 'employes', 'dimes', 'budgets']:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]
        
        print("📊 Données à migrer:")
        for table, count in counts.items():
            print(f"   - {table}: {count} enregistrements")
        
    except Exception as e:
        print(f"❌ Erreur lecture source: {e}")
        source_conn.close()
        return False
    
    # Étape 4: Créer la base chiffrée
    print("\n[4/5] Création de la base chiffrée...")
    try:
        # Supprimer l'ancienne si elle existe
        if os.path.exists(encrypted_db):
            os.remove(encrypted_db)
        
        # Créer la nouvelle base chiffrée
        dest_conn = sqlcipher.connect(encrypted_db)
        dest_conn.execute(f"PRAGMA key = '{encryption_key}'")
        dest_conn.execute("PRAGMA cipher_compatibility = 4")  # Version SQLCipher 4
        
        # Copier le schéma et les données via iterdump
        for line in source_conn.iterdump():
            if line not in ('BEGIN;', 'COMMIT;'):  # Éviter les transactions imbriquées
                try:
                    dest_conn.execute(line)
                except Exception as e:
                    # Certaines commandes peuvent échouer (PRAGMA, etc.)
                    if "already exists" not in str(e):
                        print(f"⚠️ Attention: {e}")
        
        dest_conn.commit()
        print("✅ Base chiffrée créée")
        
        # Vérifier les données copiées
        dest_cursor = dest_conn.cursor()
        dest_counts = {}
        for table in ['revenus', 'depenses', 'employes', 'dimes', 'budgets']:
            dest_cursor.execute(f"SELECT COUNT(*) FROM {table}")
            dest_counts[table] = dest_cursor.fetchone()[0]
        
        print("\n📊 Vérification de la migration:")
        all_ok = True
        for table in counts:
            source_count = counts[table]
            dest_count = dest_counts[table]
            status = "✅" if source_count == dest_count else "❌"
            print(f"   {status} {table}: {source_count} → {dest_count}")
            if source_count != dest_count:
                all_ok = False
        
        if not all_ok:
            print("\n❌ ERREUR: Certaines données n'ont pas été migrées correctement!")
            dest_conn.close()
            source_conn.close()
            return False
        
    except Exception as e:
        print(f"❌ Erreur création base chiffrée: {e}")
        if 'dest_conn' in locals():
            dest_conn.close()
        source_conn.close()
        return False
    
    # Étape 5: Remplacement
    print("\n[5/5] Remplacement de la base...")
    try:
        dest_conn.close()
        source_conn.close()
        
        # Renommer l'ancienne (au cas où)
        old_db = os.path.join(app_dir, "finances_eglise.db.old")
        if os.path.exists(old_db):
            os.remove(old_db)
        os.rename(source_db, old_db)
        
        # Renommer la nouvelle
        os.rename(encrypted_db, source_db)
        
        print("✅ Migration terminée avec succès!")
        print(f"\n⚠️ IMPORTANT:")
        print(f"   - Votre base de données est maintenant CHIFFRÉE")
        print(f"   - La clé est stockée dans: {os.path.join(app_dir, '.encryption_key')}")
        print(f"   - Backup de l'ancienne base: {backup_db}")
        print(f"   - Backup de la clé: Documents/EFinance_Key_Backup.txt")
        print(f"\n   🔒 CONSERVEZ PRÉCIEUSEMENT LE BACKUP DE LA CLÉ!")
        print(f"   Sans elle, les données sont IRRÉCUPÉRABLES.")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur remplacement: {e}")
        return False

if __name__ == "__main__":
    print("\n⚠️  IMPORTANT ⚠️")
    print("Ce script va chiffrer votre base de données.")
    print("Un backup sera créé automatiquement.")
    print("\nFermez EFinance avant de continuer!")
    
    input("\nAppuyez sur ENTRÉE pour continuer (ou CTRL+C pour annuler)...")
    
    success = migrate_database_to_encrypted()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ MIGRATION RÉUSSIE!")
        print("=" * 60)
        print("\nVous pouvez maintenant relancer EFinance.")
        print("La base de données sera automatiquement déchiffrée au démarrage.")
    else:
        print("\n" + "=" * 60)
        print("❌ ÉCHEC DE LA MIGRATION")
        print("=" * 60)
        print("\nVotre base de données originale n'a PAS été modifiée.")
        print("Contactez le support si le problème persiste.")
    
    input("\nAppuyez sur ENTRÉE pour fermer...")
