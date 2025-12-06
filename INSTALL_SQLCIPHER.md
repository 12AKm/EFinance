# Installation de pysqlcipher3

## Pour Windows

### Option 1: pip (Recommandé)
```bash
pip install pysqlcipher3
```

### Option 2: Si l'option 1 échoue
```bash
# Installer les binaires précompilés
pip install pysqlcipher3-binary
```

### Option 3: Si tout échoue
Télécharger le wheel depuis:
https://www.lfd.uci.edu/~gohlke/pythonlibs/#pysqlcipher3

Puis installer:
```bash
pip install pysqlcipher3-x.x.x-cpXX-cpXX-win_amd64.whl
```

## Vérification de l'installation

```python
try:
    from pysqlcipher3 import dbapi2 as sqlcipher
    print("✅ pysqlcipher3 installé avec succès!")
except ImportError:
    print("❌ pysqlcipher3 non disponible")
```

## Fallback si impossibilité d'installer

Si aucune option ne fonctionne, le code utilisera automatiquement une alternative avec la bibliothèque `cryptography` (incluse par défaut avec Python).
