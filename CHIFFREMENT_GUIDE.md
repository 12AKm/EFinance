# Guide d'Utilisation: Chiffrement de la Base de Données

## Vue d'Ensemble

Votre base de données EFinance peut maintenant être **chiffrée automatiquement** avec SQLCipher. La clé de chiffrement est générée et stockée automatiquement - aucune intervention manuelle requise.

---

## Installation

### Étape 1: Installer SQLCipher

Ouvrez un terminal et exécutez:

```bash
pip install pysqlcipher3
```

**Si ça échoue**, consultez [INSTALL_SQLCIPHER.md](file:///c:/Users/AKm.ADOLPHE_ESCOBAR/Desktop/AD_Kimi2/INSTALL_SQLCIPHER.md) pour les alternatives.

### Étape 2: Migrer la Base Existante (Si vous avez déjà des données)

**⚠️ IMPORTANT: Fermez EFinance complètement avant cette étape!**

Exécutez le script de migration:

```bash
python migrate_to_encrypted.py
```

Le script va:
- ✅ Créer un backup automatique
- ✅ Générer une clé de chiffrement sécurisée
- ✅ Chiffrer toutes vos données
- ✅ Vérifier l'intégrité des données migrées
- ✅ Créer un backup de la clé dans `Documents/EFinance_Key_Backup.txt`

### Étape 3: Relancer EFinance

Démarrez normalement l'application. Elle détectera automatiquement:
- La base chiffrée
- La clé de chiffrement
- Tout se déchiffrera transparentement!

---

## Comment Ça Marche?

### Génération Automatique de la Clé

Au premier lancement après installation de SQLCipher:
1. `key_manager.py` génère une clé aléatoire de 256 bits
2. La clé est sauvegardée dans: `AppData\Local\EFinance\.encryption_key` (fichier caché)
3. Un backup est créé automatiquement dans: `Documents\EFinance_Key_Backup.txt`

### Utilisation Quotidienne

Rien ne change! L'application fonctionne exactement comme avant:
- Lancement normal
- Aucun mot de passe à saisir
- Déchiffrement automatique invisible

### Protection

Votre base de données est désormais **illisible** sans la clé:
- ✅ Impossible d'ouvrir avec DB Browser for SQLite
- ✅ Impossible d'extraire les données avec des outils tiers
- ✅ Protection contre le vol de données

---

## Backup et Sécurité

### 📂 Fichiers Critiques

**Clé de chiffrement:**
- Principal: `C:\Users\<USER>\AppData\Local\EFinance\.encryption_key`
- Backup: `C:\Users\<USER>\Documents\EFinance_Key_Backup.txt`

**Base de données:**
- Chiffrée: `C:\Users\<USER>\AppData\Local\EFinance\finances_eglise.db`
- Backup (après migration): `finances_eglise_backup_YYYYMMDD_HHMMSS.db`

### ⚠️ RÈGLES D'OR

1. **NE JAMAIS supprimer** `EFinance_Key_Backup.txt`
2. **Sauvegarder** ce fichier sur une clé USB ou cloud
3. **Sans la clé = données irrécupérables**

### Restauration en Cas de Problème

Si vous perdez la clé mais avez le backup:

```python
# Copier le backup de la clé
copy "Documents\EFinance_Key_Backup.txt" "AppData\Local\EFinance\.encryption_key"
```

Si vous perdez TOUT (clé + backup):
- Utilisez le backup automatique de la base (`finances_eglise_backup_*.db`)
- Renommez-le en `finances_eglise.db`
- ⚠️ Cette base sera NON chiffrée

---

## Vérification

### Tester si le Chiffrement Fonctionne

1. Installez [DB Browser for SQLite](https://sqlitebrowser.org/)
2. Tentez d'ouvrir `finances_eglise.db`
3. **Résultat attendu**: Erreur "file is not a database" ✅

### Logs à Vérifier

Au démarrage d'EFinance, consultez `efinance.log`:

```
✅ SQLCipher disponible - Base de données chiffrée
🔐 Clé de chiffrement chargée
```

Si vous voyez:
```
⚠️ SQLCipher non disponible - Base NON chiffrée
```
→ Installez pysqlcipher3

---

## FAQ

### Q: L'application est plus lente avec le chiffrement?
**R**: Impact négligeable (< 5% sur les opération). Imperceptible en usage normal.

### Q: Puis-je utiliser la même base sur un autre ordinateur?
**R**: Oui! Copiez:
1. `finances_eglise.db`
2. `.encryption_key`

Sur le nouvel ordinateur dans le même dossier AppData.

### Q: Que se passe-t-il si pysqlcipher3 n'est pas installé?
**R**: L'application fonctionne normalement en mode **NON chiffré**. Aucune erreur.

### Q: Puis-je désactiver le chiffrement?
**R**: Oui. Supprimez `.encryption_key`. Au prochain démarrage:
- Si la base est chiffrée: erreur
- Si base non chiffrée: fonctionne normalement

Pour déchiffrer une base existante, utilisez le backup non chiffré.

---

## Support

En cas de problème:
1. Consultez `efinance.log`
2. Vérifiez que `.encryption_key` existe
3. Tentez de restaurer depuis le backup

**Perte de clé = perte de données définitive. Sauvegardez le fichier de clé!**
