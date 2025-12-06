# EFinance - Système de Gestion Financière pour Églises

![Version](https://img.shields.io/badge/version-2.5.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.12-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## 📋 Description

EFinance est une application de bureau complète pour la gestion financière des églises. Elle permet de gérer les revenus, dépenses, dîmes, salaires des employés, budgets et de générer des rapports détaillés.

### ✨ Fonctionnalités Principales

- 💰 **Gestion des Revenus**: Suivi complet des revenus avec catégorisation
- 💸 **Gestion des Dépenses**: Enregistrement et suivi des dépenses
- 🙏 **Gestion des Dîmes**: Suivi des dîmes par personne et par période
- 👥 **Gestion des Employés**: Salaires, contrats et informations du personnel
- 📊 **Budget**: Planification et suivi budgétaire
- 📈 **Rapports**: Génération de rapports PDF détaillés
- 🔒 **Sécurité**: Chiffrement automatique de la base de données (AES-256)

### 🚀 Nouveautés v2.5.0

- ✅ **Chiffrement automatique** de la base de données avec `cryptography`
- ✅ **Navigation ultra-rapide** avec système de cache des vues
- ✅ **Démarrage accéléré** (-70% de temps)
- ✅ **Interface optimisée** avec filtres améliorés
- ✅ **Lazy loading** pour des performances maximales

## 🛠️ Technologies

- **Framework UI**: CustomTkinter
- **Base de données**: SQLite avec chiffrement AES-256
- **Génération PDF**: FPDF
- **Chiffrement**: cryptography (Fernet)
- **Langage**: Python 3.12

## 📦 Installation

### Prérequis

- Python 3.12 ou supérieur
- Windows 10/11 (64-bit)

### Installation depuis les sources

```bash
# Cloner le dépôt
git clone https://github.com/12AKm/EFinance.git
cd EFinance

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main0.py
```

### Installation via l'installateur

Téléchargez la dernière version depuis [Releases](https://github.com/12AKm/EFinance/releases) et exécutez `EFinance_v2.5.0_Setup.exe`.

## 🔐 Sécurité

### Chiffrement de la Base de Données

La base de données est automatiquement chiffrée avec AES-256. Une clé unique est générée lors de la première utilisation.

**⚠️ IMPORTANT**: 
- La clé de chiffrement est sauvegardée dans `Documents/EFinance_Key_Backup.txt`
- **Conservez ce fichier en lieu sûr** (clé USB, cloud)
- Sans cette clé, vos données sont **IRRÉCUPÉRABLES**

Pour plus d'informations, consultez [CHIFFREMENT_GUIDE.md](CHIFFREMENT_GUIDE.md).

## 📚 Documentation

- [Guide de Chiffrement](CHIFFREMENT_GUIDE.md)
- [Audit de Sécurité](Documentation/security_audit.md)
- [Installation SQLCipher](INSTALL_SQLCIPHER.md)

## 🧪 Tests

```bash
# Tests unitaires
python test_dimes.py
python test_encryption.py
```

## 🏗️ Structure du Projet

```
EFinance/
├── main0.py              # Point d'entrée de l'application
├── back.py               # Logique métier et base de données
├── config.py             # Configuration et couleurs
├── key_manager.py        # Gestion des clés de chiffrement
├── db_encryption.py      # Module de chiffrement
├── pdf_export.py         # Génération de PDF
├── views/                # Vues de l'interface
│   ├── dashboard_view.py
│   ├── revenus_view.py
│   ├── depenses_view.py
│   ├── employes_view.py
│   ├── dimes_view.py
│   ├── budget_view.py
│   └── rapports_view.py
├── icon.ico              # Icône de l'application
├── EFinance.iss          # Script Inno Setup
└── requirements.txt      # Dépendances Python
```

## 🚀 Développement

### Créer un Installateur

1. Installer [Inno Setup](https://jrsoftware.org/isdl.php)
2. Compiler avec PyInstaller:
   ```bash
   pyinstaller --onedir --windowed --icon=icon.ico --name=EFinance main0.py
   ```
3. Compiler avec Inno Setup:
   ```
   Ouvrir EFinance.iss et cliquer sur "Build" → "Compile"
   ```

### Performance

- **Temps de démarrage**: ~0.7 seconde
- **Navigation**: Instantanée
- **Base de données**: Chiffrée automatiquement

## 📄 Licence

Copyright © 2025 AKm.ADOLPHE_ESCOBAR

Ce projet est sous licence MIT. Voir le fichier LICENSE pour plus de détails.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit vos changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📞 Support

Pour toute question ou problème:
- Ouvrir une [issue](https://github.com/12AKm/EFinance/issues)
- Email: [votre-email@exemple.com]

## 🙏 Remerciements

Merci à tous les contributeurs qui ont participé à ce projet.

---

**⭐ Si ce projet vous aide, n'hésitez pas à lui donner une étoile !**
