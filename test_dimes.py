from back import GestionFinances

gestion = GestionFinances()

print("--- Test Dîmes ---")

# 1. Ajout
print("Ajout...")
ok = gestion.ajouter_dime("Test", "Dime", "Janvier", 1, "10000", 2025)
if ok:
    print("Ajout OK")
else:
    print("Echec Ajout")

# 2. Lecture
print("Lecture...")
dimes = gestion.get_dimes()
dime = next((d for d in dimes if d['nom'] == "Test" and d['prenom'] == "Dime"), None)

if dime:
    print(f"Trouvé: {dime['nom']} {dime['prenom']} - {dime['montant_xof']} XOF - Année: {dime.get('annee', 'N/A')}")
    
    # 3. Modification
    print("Modification...")
    ok = gestion.modifier_dime(dime['id'], "Test", "Dime", "Février", 2, "15000", 2024)
    if ok:
        print("Modification OK")
        dimes_v2 = gestion.get_dimes()
        dime_v2 = next((d for d in dimes_v2 if d['id'] == dime['id']), None)
        print(f"Nouveau montant: {dime_v2['montant_xof']} XOF")
    else:
        print("Echec Modification")
        
    # 4. Suppression
    print("Suppression...")
    ok = gestion.supprimer_dime(dime['id'])
    if ok:
        print("Suppression OK")
    else:
        print("Echec Suppression")
else:
    print("Dime non trouvée")
