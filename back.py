"""
back.py  –  Moteur métier unique avec gestion robuste des permissions
Montants stockés en centimes (INTEGER) – SQLite PRAGMA foreign_keys = ON
"""
from __future__ import annotations
import sqlite3
import logging
import os
import tempfile
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import List, Dict, Optional

# ========== SUPPORT SQLCIPHER ========== #
try:
    from pysqlcipher3 import dbapi2 as sqlcipher
    SQLCIPHER_AVAILABLE = True
    log_msg_cipher = "✅ SQLCipher disponible - Base de données chiffrée"
except ImportError:
    sqlcipher = None
    SQLCIPHER_AVAILABLE = False
    log_msg_cipher = "⚠️ SQLCipher non disponible - Base NON chiffrée"

DB_VERSION = 2

# ========== CONFIGURATION ROBUSTE DES CHEMINS ========== #
def get_app_data_dir():
    """Retourne le dossier de données de l'application avec création si nécessaire"""
    # Essayer d'abord le dossier AppData/Local (standard Windows)
    appdata_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "EFinance")
    try:
        os.makedirs(appdata_dir, exist_ok=True)
        # Tester les permissions d'écriture
        test_file = os.path.join(appdata_dir, "test_permissions.tmp")
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        return appdata_dir
    except Exception as e:
        # Fallback sur le dossier temp
        temp_dir = tempfile.gettempdir()
        app_dir = os.path.join(temp_dir, "EFinance")
        try:
            os.makedirs(app_dir, exist_ok=True)
            return app_dir
        except Exception:
            # Dernier fallback : temp direct
            return temp_dir

# Configuration du logging
APP_DATA_DIR = get_app_data_dir()
LOG_PATH = os.path.join(APP_DATA_DIR, "efinance.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

log = logging.getLogger("finances")
log.info(f"Dossier de données de l'application: {APP_DATA_DIR}")
log.info(log_msg_cipher)

# ========== FONCTIONS DE VALIDATION ========== #
def _date_validator(d: str) -> str:
    """YYYY-MM-DD -> renvoi la date ou ValueError"""
    datetime.strptime(d, "%Y-%m-%d")
    return d

def _montant_validator(m: str) -> int:
    """« 1250 » / « 1 250,5 » -> centimes (int)"""
    m = m.replace(" ", "").replace(",", ".")
    value = float(m) * 100
    if value <= 0:
        raise ValueError("Le montant doit être positif")
    if value > 1_000_000_000 * 100:
        raise ValueError("Montant trop élevé")
    return int(round(value))

# ========== CLASSE PRINCIPALE ========== #
class GestionFinances:
    def __init__(self, db_path: str = None):
        # Toujours utiliser le dossier app data pour la DB
        if db_path is None:
            self.db_path = os.path.join(APP_DATA_DIR, "finances_eglise.db")
        else:
            self.db_path = db_path
        
        # Charger la clé de chiffrement
        self.encryption_key = None
        self.use_file_encryption = False
        self.encryption_manager = None
        
        try:
            from key_manager import get_encryption_key
            self.encryption_key = get_encryption_key()
            
            if SQLCIPHER_AVAILABLE:
                log.info("🔐 Mode: SQLCipher (chiffrement intégré)")
            else:
                # Utiliser le chiffrement au niveau fichier
                log.info("🔐 Mode: Chiffrement fichier (cryptography)")
                from db_encryption import EncryptedDatabaseManager
                self.use_file_encryption = True
                self.encryption_manager = EncryptedDatabaseManager(self.db_path, self.encryption_key)
        except Exception as e:
            log.warning(f"⚠️ Impossible de charger la clé: {e}")
            log.warning("Mode: AUCUN CHIFFREMENT")
            
        log.info(f"Base de données: {self.db_path}")
        self._migrate()
        
    def _get_connection(self):
        """Méthode unique pour toutes les connexions avec gestion d'erreurs robuste"""
        import time
        max_retries = 3
        
        # Déchiffrer le fichier si nécessaire
        if self.use_file_encryption and self.encryption_manager:
            if not self.encryption_manager.ensure_decrypted():
                raise Exception("Impossible de déchiffrer la base de données")
        
        # S'assurer que le dossier parent existe
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            try:
                os.makedirs(db_dir, exist_ok=True)
            except Exception as e:
                log.error(f"Impossible de créer le dossier {db_dir}: {e}")
                # Fallback vers un emplacement sûr
                self.db_path = os.path.join(APP_DATA_DIR, "finances_eglise.db")
        
        # Déterminer si on utilise SQLCipher ou SQLite standard
        use_cipher = SQLCIPHER_AVAILABLE and self.encryption_key is not None
        
        for attempt in range(max_retries):
            try:
                if use_cipher:
                    # Connexion chiffrée avec SQLCipher
                    conn = sqlcipher.connect(self.db_path, timeout=10, check_same_thread=False)
                    conn.execute(f"PRAGMA key = '{self.encryption_key}'")
                    conn.execute("PRAGMA cipher_compatibility = 4")
                else:
                    # Connexion standard SQLite
                    conn = sqlite3.connect(self.db_path, timeout=10, check_same_thread=False)
                
                conn.execute("PRAGMA busy_timeout = 5000")
                conn.execute("PRAGMA foreign_keys = ON")
                return conn
                
            except (sqlite3.OperationalError, Exception) as oe:
                error_msg = str(oe)
                
                # Erreur de clé incorrecte (SQLCipher)
                if "file is not a database" in error_msg or "file is encrypted" in error_msg:
                    if use_cipher:
                        log.error("❌ Clé de chiffrement incorrecte ou base corrompue")
                        raise Exception("Impossible de déchiffrer la base de données. Clé incorrecte?")
                    else:
                        log.error("❌ La base semble chiffrée mais SQLCipher n'est pas disponible")
                        raise Exception("Base chiffrée détectée. Installez pysqlcipher3.")
                
                if "locked" in error_msg and attempt < max_retries - 1:
                    log.warning(f"DB verrouillée, tentative {attempt + 1}/{max_retries}")
                    time.sleep(0.5)
                    continue
                elif "unable to open database file" in error_msg:
                    log.error(f"Impossible d'ouvrir la DB: {self.db_path}")
                    # Recréer le dossier et réessayer
                    try:
                        db_dir = os.path.dirname(self.db_path)
                        if db_dir and not os.path.exists(db_dir):
                            os.makedirs(db_dir, exist_ok=True)
                        if attempt == max_retries - 1:
                            raise
                    except Exception as e:
                        log.error(f"Échec création dossier: {e}")
                        if attempt == max_retries - 1:
                            raise
                else:
                    log.error(f"Erreur DB: {error_msg}")
                    if attempt == max_retries - 1:
                        raise
    
    def _close_connection_and_encrypt(self, conn):
        """Ferme la connexion et re-chiffre si nécessaire"""
        conn.close()
        
        # Re-chiffrer le fichier si nécessaire
        if self.use_file_encryption and self.encryption_manager:
            self.encryption_manager.ensure_encrypted()

    # ========== MIGRATION ========== #
    def _migrate(self):
        first_run = not Path(self.db_path).exists()
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("PRAGMA foreign_keys = ON")
            
            # ----- nettoyage au cas où -----
            cur = conn.cursor()
            cur.execute("SELECT * FROM employes ORDER BY nom, prenom")
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()
            
    def supprimer_employe(self, employe_id: int) -> bool:
        try:
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM employes WHERE id=?", (employe_id,))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("supprimer_employe")
            return False
        
    # ------------- BUDGET ------------- #
    def ajouter_budget(self, groupe: str, categorie: str, montant_str: str, 
                    annee: int, description: str = "") -> bool:
        try:
            montant = _montant_validator(montant_str)
            
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("""
                    INSERT OR REPLACE INTO budgets(groupe, categorie, montant, annee, description)
                    VALUES (?,?,?,?,?)
                """, (groupe, categorie, montant, annee, description))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("ajouter_budget")
            return False

    def get_budgets_annee(self, annee: int) -> List[Dict]:
        conn = self._get_connection()
        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("""
                SELECT *, montant/100.0 AS montant_xof
                FROM budgets 
                WHERE annee = ?
                ORDER BY groupe, categorie
            """, (annee,))
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_totaux_budget_annee(self, annee: int) -> Dict:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT SUM(montant) FROM budgets WHERE annee = ? AND groupe = 'charge'", (annee,))
            total_charges = cur.fetchone()[0] or 0
            
            cur.execute("SELECT SUM(montant) FROM budgets WHERE annee = ? AND groupe = 'produit'", (annee,))
            total_produits = cur.fetchone()[0] or 0
            
            return {
                "total_charges": total_charges // 100,
                "total_produits": total_produits // 100,
                "total_budget": (total_charges + total_produits) // 100
            }
        finally:
            conn.close()

    def supprimer_budget(self, budget_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM budgets WHERE id=?", (budget_id,))
            conn.commit()
            return True
        except Exception:
            log.exception("supprimer_budget")
            return False
        finally:
            conn.close()
            
    # ------------- STATISTIQUES ------------- #
    def get_solde_actuel(self) -> float:
        rev = self.get_statistiques_revenus()["total_general"]
        dep = self.get_statistiques_depenses()["total_general"]
        return rev - dep
    
    def get_rapport_mensuel(self, mois: int, annee: int) -> Dict:
        debut = date(annee, mois, 1)
        fin_mois = (debut.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        revenus = self.get_revenus_periode(debut.isoformat(), fin_mois.isoformat())
        depenses = self.get_depenses_periode(debut.isoformat(), fin_mois.isoformat())
        total_rev = sum(r["montant_xof"] for r in revenus)
        total_dep = sum(d["montant_xof"] for d in depenses)
        return {"periode": f"{mois:02d}/{annee}",
                "total_revenus": total_rev,
                "total_depenses": total_dep,
                "solde": total_rev - total_dep,
                "revenus": revenus,
                "depenses": depenses}

    def get_rapport_detaille(self, debut: str, fin: str) -> Dict:
        debut, fin = _date_validator(debut), _date_validator(fin)
        revenus = self.get_revenus_periode(debut, fin)
        depenses = self.get_depenses_periode(debut, fin)
        rev_cat = {}
        for r in revenus:
            cat = r.get("categorie") or "non_catégorisé"
            rev_cat[cat] = rev_cat.get(cat, 0) + r["montant_xof"]
        # Toujours utiliser le dossier app data pour la DB
        if db_path is None:
            self.db_path = os.path.join(APP_DATA_DIR, "finances_eglise.db")
        else:
            self.db_path = db_path
            
        log.info(f"Base de données: {self.db_path}")
        self._migrate()
        
    def _get_connection(self):
        """Méthode unique pour toutes les connexions avec gestion d'erreurs robuste"""
        import time
        max_retries = 3
        
        # S'assurer que le dossier parent existe
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            try:
                os.makedirs(db_dir, exist_ok=True)
            except Exception as e:
                log.error(f"Impossible de créer le dossier {db_dir}: {e}")
                # Fallback vers un emplacement sûr
                self.db_path = os.path.join(APP_DATA_DIR, "finances_eglise.db")
        
        for attempt in range(max_retries):
            try:
                conn = sqlite3.connect(self.db_path, timeout=10, check_same_thread=False)
                conn.execute("PRAGMA busy_timeout = 5000")
                conn.execute("PRAGMA foreign_keys = ON")
                return conn
            except sqlite3.OperationalError as oe:
                error_msg = str(oe)
                if "locked" in error_msg and attempt < max_retries - 1:
                    log.warning(f"DB verrouillée, tentative {attempt + 1}/{max_retries}")
                    time.sleep(0.5)
                    continue
                elif "unable to open database file" in error_msg:
                    log.error(f"Impossible d'ouvrir la DB: {self.db_path}")
                    # Recréer le dossier et réessayer
                    try:
                        db_dir = os.path.dirname(self.db_path)
                        if db_dir and not os.path.exists(db_dir):
                            os.makedirs(db_dir, exist_ok=True)
                        if attempt == max_retries - 1:
                            # Dernière tentative
                            conn = sqlite3.connect(self.db_path, timeout=10, check_same_thread=False)
                            conn.execute("PRAGMA busy_timeout = 5000")
                            return conn
                    except Exception as e:
                        log.error(f"Échec création dossier: {e}")
                        if attempt == max_retries - 1:
                            raise
                else:
                    log.error(f"Erreur DB: {error_msg}")
                    if attempt == max_retries - 1:
                        raise
            except Exception as e:
                log.error(f"Erreur inattendue: {e}")
                if attempt == max_retries - 1:
                    raise

    # ========== MIGRATION ========== #
    def _migrate(self):
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            
            # Tables existantes
            cur.execute("""
                CREATE TABLE IF NOT EXISTS revenus(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,
                    categorie TEXT,
                    montant INTEGER NOT NULL,
                    description TEXT,
                    date_transaction DATE DEFAULT CURRENT_DATE
                )
            """)
            
            cur.execute("""
                CREATE TABLE IF NOT EXISTS depenses(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,
                    employe_id INTEGER,
                    nom_employe_libre TEXT,
                    montant INTEGER NOT NULL,
                    description TEXT,
                    date_transaction DATE DEFAULT CURRENT_DATE,
                    FOREIGN KEY(employe_id) REFERENCES employes(id)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS budgets(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    groupe TEXT NOT NULL,
                    categorie TEXT NOT NULL,
                    montant INTEGER NOT NULL,
                    annee INTEGER NOT NULL,
                    description TEXT,
                    UNIQUE(groupe, categorie, annee)
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS dimes(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prenom TEXT NOT NULL,
                    mois TEXT NOT NULL,
                    semaine INTEGER NOT NULL,
                    montant INTEGER NOT NULL,
                    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Gestion de la table employes avec migration
            cur.execute("PRAGMA table_info(employes)")
            colonnes_existantes = [row[1] for row in cur.fetchall()]
            
            if not colonnes_existantes:
                # Création initiale
                cur.execute("""
                    CREATE TABLE employes(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nom TEXT NOT NULL,
                        prenom TEXT NOT NULL,
                        fonction TEXT NOT NULL,
                        date_naissance DATE,
                        date_embauche DATE,
                        date_debauche DATE,
                        statut TEXT,
                        nombre_enfants INTEGER DEFAULT 0,
                        date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(nom, prenom)
                    )
                """)
            elif "date_naissance" not in colonnes_existantes:
                log.info("Migration: Ajout des nouveaux champs employés")
                cur.execute("""
                    CREATE TABLE employes_new(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nom TEXT NOT NULL,
                        prenom TEXT NOT NULL,
                        fonction TEXT NOT NULL,
                        date_naissance DATE,
                        date_embauche DATE,
                        date_debauche DATE,
                        statut TEXT,
                        nombre_enfants INTEGER DEFAULT 0,
                        date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(nom, prenom)
                    )
                """)
                # Copie des données existantes
                cur.execute("""
                    INSERT INTO employes_new(id, nom, prenom, fonction, date_creation)
                    SELECT id, nom, prenom, fonction, date_creation
                    FROM employes
                """)
                cur.execute("DROP TABLE employes")
                cur.execute("ALTER TABLE employes_new RENAME TO employes")

            # Gestion de la table dimes avec migration (ajout colonne annee)
            cur.execute("PRAGMA table_info(dimes)")
            cols_dimes = [row[1] for row in cur.fetchall()]
            
            if "annee" not in cols_dimes:
                log.info("Migration: Ajout colonne annee dans dimes")
                # Cas simple : la table existe déjà mais sans annee, ou vide ?
                # Comme on a déjà un CREATE TABLE IF NOT EXISTS plus haut qui ne mettait pas annee...
                # Le CREATE plus haut (lignes 365-373) doit aussi être mis à jour pour les nouvelles install ?
                # Pour éviter la complexité, on va juste recréer la table si la colonne manque.
                
                cur.execute("""
                    CREATE TABLE dimes_new(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nom TEXT NOT NULL,
                        prenom TEXT NOT NULL,
                        mois TEXT NOT NULL,
                        semaine INTEGER NOT NULL,
                        montant INTEGER NOT NULL,
                        annee INTEGER NOT NULL DEFAULT 2025,
                        date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                # Copie data existante (annee = current year 2025 approx)
                cur.execute("""
                    INSERT INTO dimes_new(id, nom, prenom, mois, semaine, montant, date_creation)
                    SELECT id, nom, prenom, mois, semaine, montant, date_creation
                    FROM dimes
                """)
                cur.execute("DROP TABLE dimes")
                cur.execute("ALTER TABLE dimes_new RENAME TO dimes")
            
             # Mise à jour du CREATE TABLE initial pour les futures installs
             # (On ne peut pas modifier le bloc plus haut facilement sans un gros replace, 
             # mais cette logic de migration couvre tout le monde).

            conn.commit()
        finally:
            conn.close()
            
    def supprimer_employe(self, employe_id: int) -> bool:
        try:
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM employes WHERE id=?", (employe_id,))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("supprimer_employe")
            return False
        
    # ------------- BUDGET ------------- #
    def ajouter_budget(self, groupe: str, categorie: str, montant_str: str, 
                    annee: int, description: str = "") -> bool:
        try:
            montant = _montant_validator(montant_str)
            
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("""
                    INSERT OR REPLACE INTO budgets(groupe, categorie, montant, annee, description)
                    VALUES (?,?,?,?,?)
                """, (groupe, categorie, montant, annee, description))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("ajouter_budget")
            return False

    def get_budgets_annee(self, annee: int) -> List[Dict]:
        conn = self._get_connection()
        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("""
                SELECT *, montant/100.0 AS montant_xof
                FROM budgets 
                WHERE annee = ?
                ORDER BY groupe, categorie
            """, (annee,))
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_totaux_budget_annee(self, annee: int) -> Dict:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT SUM(montant) FROM budgets WHERE annee = ? AND groupe = 'charge'", (annee,))
            total_charges = cur.fetchone()[0] or 0
            
            cur.execute("SELECT SUM(montant) FROM budgets WHERE annee = ? AND groupe = 'produit'", (annee,))
            total_produits = cur.fetchone()[0] or 0
            
            return {
                "total_charges": total_charges // 100,
                "total_produits": total_produits // 100,
                "total_budget": (total_charges + total_produits) // 100
            }
        finally:
            conn.close()

    def supprimer_budget(self, budget_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM budgets WHERE id=?", (budget_id,))
            conn.commit()
            return True
        except Exception:
            log.exception("supprimer_budget")
            return False
        finally:
            conn.close()
            
    # ------------- STATISTIQUES ------------- #
    def get_solde_actuel(self) -> float:
        rev = self.get_statistiques_revenus()["total_general"]
        dep = self.get_statistiques_depenses()["total_general"]
        return rev - dep
    
    def get_rapport_mensuel(self, mois: int, annee: int) -> Dict:
        debut = date(annee, mois, 1)
        fin_mois = (debut.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        revenus = self.get_revenus_periode(debut.isoformat(), fin_mois.isoformat())
        depenses = self.get_depenses_periode(debut.isoformat(), fin_mois.isoformat())
        total_rev = sum(r["montant_xof"] for r in revenus)
        total_dep = sum(d["montant_xof"] for d in depenses)
        return {"periode": f"{mois:02d}/{annee}",
                "total_revenus": total_rev,
                "total_depenses": total_dep,
                "solde": total_rev - total_dep,
                "revenus": revenus,
                "depenses": depenses}

    def get_rapport_detaille(self, debut: str, fin: str) -> Dict:
        debut, fin = _date_validator(debut), _date_validator(fin)
        revenus = self.get_revenus_periode(debut, fin)
        depenses = self.get_depenses_periode(debut, fin)
        rev_cat = {}
        for r in revenus:
            cat = r.get("categorie") or "non_catégorisé"
            rev_cat[cat] = rev_cat.get(cat, 0) + r["montant_xof"]
        dep_type = {}
        for d in depenses:
            dep_type[d["type"]] = dep_type.get(d["type"], 0) + d["montant_xof"]
        return {"periode": {"debut": debut, "fin": fin},
                "revenus": {"total": sum(r["montant_xof"] for r in revenus),
                            "par_categorie": rev_cat,
                            "nombre": len(revenus)},
                "depenses": {"total": sum(d["montant_xof"] for d in depenses),
                            "par_type": dep_type,
                            "nombre": len(depenses)},
                "solde_periode": sum(r["montant_xof"] for r in revenus) -
                                sum(d["montant_xof"] for d in depenses)}

    # ========== MÉTHODES MÉTIER RESTAURÉES ========== #

    # ------------- REVENUS ------------- #
    def ajouter_revenu(self, type_r: str, categorie: str, montant_str: str,
                   description: str = "", date_manuelle: str = None) -> bool:
        try:
            montant = _montant_validator(montant_str)
            
            if date_manuelle:
                date_manuelle = _date_validator(date_manuelle)
                date_a_utiliser = date_manuelle
            else:
                date_a_utiliser = None
                
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                if date_a_utiliser:
                    cur.execute("""
                        INSERT INTO revenus(type, categorie, montant, description, date_transaction)
                        VALUES (?,?,?,?,?)
                    """, (type_r, categorie or None, montant, description, date_a_utiliser))
                else:
                    cur.execute("""
                        INSERT INTO revenus(type, categorie, montant, description)
                        VALUES (?,?,?,?)
                    """, (type_r, categorie or None, montant, description))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception as exc:
            log.exception("ajouter_revenu")
            return False

    def get_revenus_periode(self, debut: str, fin: str) -> List[Dict]:
        debut, fin = _date_validator(debut), _date_validator(fin)
        conn = self._get_connection()
        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("""
                SELECT *, montant/100.0 AS montant_xof
                FROM revenus
                WHERE date_transaction BETWEEN ? AND ?
                ORDER BY date_transaction DESC
            """, (debut, fin))
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_statistiques_revenus(self) -> Dict:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            total = cur.execute("SELECT SUM(montant) FROM revenus").fetchone()[0] or 0
            par_type = {row[0]: row[1] for row in
                        cur.execute("SELECT type, SUM(montant) FROM revenus GROUP BY type")}
            ce_mois = (cur.execute("""
                SELECT SUM(montant) FROM revenus
                WHERE strftime('%Y-%m', date_transaction) = strftime('%Y-%m', 'now')
            """).fetchone()[0] or 0)
            return {"total_general": total // 100,
                    "par_type": {k: v // 100 for k, v in par_type.items()},
                    "ce_mois": ce_mois // 100}
        finally:
            conn.close()

    def supprimer_revenu(self, revenu_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM revenus WHERE id=?", (revenu_id,))
            conn.commit()
            return True
        except Exception:
            log.exception("supprimer_revenu")
            return False
        finally:
            conn.close()

    # ------------- DÉPENSES ------------- #
    def ajouter_depense(self, type_d: str, montant_str: str,
                    employe_id: Optional[int] = None,
                    nom_employe_libre: str = "",
                    description: str = "",
                    date_manuelle: str = None) -> bool:
        try:
            montant = _montant_validator(montant_str)
            
            if date_manuelle:
                date_manuelle = _date_validator(date_manuelle)
                date_a_utiliser = date_manuelle
            else:
                date_a_utiliser = None
                
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                if date_a_utiliser:
                    cur.execute("""
                        INSERT INTO depenses(type, employe_id, nom_employe_libre, montant, description, date_transaction)
                        VALUES (?,?,?,?,?,?)
                    """, (type_d, employe_id, nom_employe_libre or None, montant, description, date_a_utiliser))
                else:
                    cur.execute("""
                        INSERT INTO depenses(type, employe_id, nom_employe_libre, montant, description)
                        VALUES (?,?,?,?,?)
                    """, (type_d, employe_id, nom_employe_libre or None, montant, description))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("ajouter_depense")
            return False
    
    def get_depenses_periode(self, debut: str, fin: str) -> List[Dict]:
        debut, fin = _date_validator(debut), _date_validator(fin)
        conn = self._get_connection()
        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("""
                SELECT d.*, d.montant/100.0 AS montant_xof,
                    e.nom, e.prenom, e.fonction
                FROM depenses d
                LEFT JOIN employes e ON e.id = d.employe_id
                WHERE d.date_transaction BETWEEN ? AND ?
                ORDER BY d.date_transaction DESC
            """, (debut, fin))
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_statistiques_depenses(self) -> Dict:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            total = cur.execute("SELECT SUM(montant) FROM depenses").fetchone()[0] or 0
            par_type = {row[0]: row[1] for row in
                        cur.execute("SELECT type, SUM(montant) FROM depenses GROUP BY type")}
            ce_mois = (cur.execute("""
                SELECT SUM(montant) FROM depenses
                WHERE strftime('%Y-%m', date_transaction) = strftime('%Y-%m', 'now')
            """).fetchone()[0] or 0)
            return {"total_general": total // 100,
                    "par_type": {k: v // 100 for k, v in par_type.items()},
                    "ce_mois": ce_mois // 100}
        finally:
            conn.close()

    def supprimer_depense(self, depense_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM depenses WHERE id=?", (depense_id,))
            conn.commit()
            return True
        except Exception:
            log.exception("supprimer_depense")
            return False
        finally:
            conn.close()

    # ------------- EMPLOYES ------------- #
    def ajouter_employe(self, nom: str, prenom: str, fonction: str, 
                       date_naissance: str = None, date_embauche: str = None,
                       statut: str = None, nombre_enfants: int = 0) -> bool:
        try:
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("""
                    INSERT INTO employes(nom, prenom, fonction, date_naissance, date_embauche, statut, nombre_enfants)
                    VALUES (?,?,?,?,?,?,?)
                """, (nom, prenom, fonction, date_naissance, date_embauche, statut, nombre_enfants))
                conn.commit()
                return True
            finally:
                conn.close()
        except sqlite3.IntegrityError:
            log.warning("Employe deja existant : %s %s", nom, prenom)
            return False
            log.exception("ajouter_employe")
            return False

    def modifier_employe(self, employe_id: int, nom: str, prenom: str, fonction: str, 
                        date_naissance: str = None, date_embauche: str = None,
                        date_debauche: str = None, statut: str = None, 
                        nombre_enfants: int = 0) -> bool:
        try:
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("""
                    UPDATE employes 
                    SET nom=?, prenom=?, fonction=?, date_naissance=?, 
                        date_embauche=?, date_debauche=?, statut=?, nombre_enfants=?
                    WHERE id=?
                """, (nom, prenom, fonction, date_naissance, date_embauche, 
                      date_debauche, statut, nombre_enfants, employe_id))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("modifier_employe")
            return False

    def get_employes(self) -> List[Dict]:
        conn = self._get_connection()
        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM employes ORDER BY nom, prenom")
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    # ------------- DÎMES ------------- #
    def ajouter_dime(self, nom: str, prenom: str, mois: str, semaine: int, montant_str: str, annee: int) -> bool:
        try:
            montant = _montant_validator(montant_str)
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("""
                    INSERT INTO dimes(nom, prenom, mois, semaine, montant, annee)
                    VALUES (?,?,?,?,?,?)
                """, (nom, prenom, mois, semaine, montant, annee))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("ajouter_dime")
            return False

    def modifier_dime(self, dime_id: int, nom: str, prenom: str, mois: str, semaine: int, montant_str: str, annee: int) -> bool:
        try:
            montant = _montant_validator(montant_str)
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("""
                    UPDATE dimes
                    SET nom=?, prenom=?, mois=?, semaine=?, montant=?, annee=?
                    WHERE id=?
                """, (nom, prenom, mois, semaine, montant, annee, dime_id))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("modifier_dime")
            return False

    def supprimer_dime(self, dime_id: int) -> bool:
        try:
            conn = self._get_connection()
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM dimes WHERE id=?", (dime_id,))
                conn.commit()
                return True
            finally:
                conn.close()
        except Exception:
            log.exception("supprimer_dime")
            return False

    def get_dimes(self) -> List[Dict]:
        conn = self._get_connection()
        try:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("""
                SELECT *, montant/100.0 AS montant_xof 
                FROM dimes 
                ORDER BY date_creation DESC
            """)
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()
