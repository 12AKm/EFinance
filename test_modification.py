from back import GestionFinances
import os

# Initialisation
gestion = GestionFinances()

# 1. Ajout d'un employé de test
nom = "Test"
prenom = "Modification"
fonction = "Autre"
print(f"Ajout de {nom} {prenom}...")
gestion.ajouter_employe(nom, prenom, fonction, date_embauche="2023-01-01")

# Récupération de l'ID
employes = gestion.get_employes()
emp = next((e for e in employes if e['nom'] == nom and e['prenom'] == prenom), None)

if emp:
    print(f"Employé trouvé: ID {emp['id']}")
    
    # 2. Modification (Ajout date débauche)
    print("Modification (ajout date débauche)...")
    ok = gestion.modifier_employe(
        emp['id'], 
        nom, prenom, fonction, 
        date_embauche="2023-01-01",
        date_debauche="2023-12-31",
        statut="Marié(e)"
    )
    
    if ok:
        print("Modification réussie.")
        
        # 3. Vérification
        employes_v2 = gestion.get_employes()
        emp_v2 = next((e for e in employes_v2 if e['id'] == emp['id']), None)
        print(f"Nouvelles données: Débauche={emp_v2['date_debauche']}, Statut={emp_v2['statut']}")
        
        if emp_v2['date_debauche'] == "2023-12-31" and emp_v2['statut'] == "Marié(e)":
            print("TEST OK: Les données ont bien été modifiées.")
        else:
            print("TEST FAILED: Les données ne correspondent pas.")
            
    else:
        print("Erreur lors de la modification.")

    # Nettoyage
    gestion.supprimer_employe(emp['id'])
    print("Employé de test supprimé.")

else:
    print("Erreur: Employé non trouvé après ajout.")
