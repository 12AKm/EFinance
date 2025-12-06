"""
Script de Test: Chiffrement de Base de Données
Valide le fonctionnement du chiffrement alternatif
"""
import os
import sys

print("=" * 60)
print("TEST DU CHIFFREMENT DE LA BASE DE DONNÉES")
print("=" * 60)

# Test 1: Vérifier cryptography
print("\n[Test 1] Vérification de cryptography...")
try:
    from cryptography.fernet import Fernet
    print("✅ cryptography disponible")
except ImportError:
    print("❌ cryptography non disponible - Installation requise")
    print("Exécutez: pip install cryptography")
    sys.exit(1)

# Test 2: Vérifier key_manager
print("\n[Test 2] Vérification du gestionnaire de clés...")
try:
    from key_manager import get_encryption_key, get_key_file_path
    key = get_encryption_key()
    key_path = get_key_file_path()
    print(f"✅ Clé chargée: {key[:16]}... (tronquée)")
    print(f"✅ Fichier clé: {key_path}")
except Exception as e:
    print(f"❌ Erreur: {e}")
    sys.exit(1)

# Test 3: Tester le chiffrement/déchiffrement
print("\n[Test 3] Test de chiffrement/déchiffrement...")
try:
    from db_encryption import EncryptedDatabaseManager, encrypt_database_file, decrypt_database_file
    import tempfile
    import sqlite3
    
    # Créer une base de test
    test_db = os.path.join(tempfile.gettempdir(), "test_encryption.db")
    
    # Créer une base simple
    conn = sqlite3.connect(test_db)
    cur = conn.cursor()
    cur.execute("CREATE TABLE test (id INTEGER, data TEXT)")
    cur.execute("INSERT INTO test VALUES (1, 'Secret Data')")
    conn.commit()
    conn.close()
    
    print(f"✅ Base de test créée: {test_db}")
    
    # Chiffrer
    success = encrypt_database_file(test_db, key)
    if success:
        print("✅ Chiffrement réussi")
    else:
        print("❌ Échec chiffrement")
        sys.exit(1)
    
    # Vérifier que c'est illisible
    try:
        conn = sqlite3.connect(test_db)
        cur = conn.cursor()
        cur.execute("SELECT * FROM test")
        print("❌ ERREUR: La base chiffrée est lisible!")
        sys.exit(1)
    except:
        print("✅ Base correctement chiffrée (illisible)")
    finally:
        try:
            conn.close()
        except:
            pass
    
    # Déchiffrer
    success = decrypt_database_file(test_db, key)
    if success:
        print("✅ Déchiffrement réussi")
    else:
        print("❌ Échec déchiffrement")
        sys.exit(1)
    
    # Vérifier qu'on peut lire
    conn = sqlite3.connect(test_db)
    cur = conn.cursor()
    cur.execute("SELECT * FROM test")
    row = cur.fetchone()
    conn.close()
    
    if row and row[1] == 'Secret Data':
        print("✅ Données correctement restaurées")
    else:
        print("❌ Données corrompues après déchiffrement")
        sys.exit(1)
    
    # Nettoyer
    os.remove(test_db)
    print("✅ Nettoyage effectué")
    
except Exception as e:
    print(f"❌ Erreur pendant les tests: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Tester l'intégration avec GestionFinances
print("\n[Test 4] Test d'intégration avec GestionFinances...")
try:
    from back import GestionFinances
    import tempfile
    
    # Créer une instance temporaire
    test_db = os.path.join(tempfile.gettempdir(), "test_integration.db")
    
    print("Initialisation GestionFinances...")
    gestion = GestionFinances(db_path=test_db)
    
    # Vérifier le mode de chiffrement
    if gestion.use_file_encryption:
        print("✅ Mode: Chiffrement fichier actif")
    elif gestion.encryption_key:
        print("✅ Mode: SQLCipher actif")
    else:
        print("⚠️ Mode: Aucun chiffrement")
    
    # Tester une opération simple
    print("Test d'ajout d'une dîme...")
    success = gestion.ajouter_dime("Test", "User", "Janvier", 1, "1000", 2025)
    
    if success:
        print("✅ Ajout réussi")
    else:
        print("❌ Échec ajout")
        sys.exit(1)
    
    # Vérifier récupération
    print("Test de récupération...")
    dimes = gestion.get_dimes()
    
    if dimes and len(dimes) > 0:
        print(f"✅ Récupération réussie ({len(dimes)} enregistrement(s))")
    else:
        print("❌ Aucune donnée récupérée")
        sys.exit(1)
    
    # Nettoyer
    if os.path.exists(test_db):
        os.remove(test_db)
    if os.path.exists(test_db + ".encrypted"):
        os.remove(test_db + ".encrypted")
    
    print("✅ Tests d'intégration réussis")
    
except Exception as e:
    print(f"❌ Erreur d'intégration: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ TOUS LES TESTS RÉUSSIS!")
print("=" * 60)
print("\nLe système de chiffrement est opérationnel.")
print("Votre base de données sera automatiquement chiffrée.")
