"""
Fichier de configuration pour l'application EFinance.
Contient les constantes, couleurs et listes de choix.
"""

# ========== COULEURS ========== #
COLORS = {
    "principale": "#4A90E2",
    "secondaire": "#87CEEB",
    "ternaire": "#B0E0E6",
    "fond": "#F0F8FF",
    "texte": "#2C3E50",
    "success": "#27AE60",
    "alerte": "#E74C3C",
    "blanc": "#FFFFFF",
    "transparent": "transparent"
}

# ========== LISTES DE CHOIX ========== #

# REVENUS
REVENUS_TYPES = [
    "Actions de grâce", 
    "Appels de fonds divers", 
    "Armée de midi", 
    "Dîmes", 
    "Dons départementaux", 
    "École du Dimanche", 
    "Fête des moissons", 
    "Financements externes", 
    "Offrandes ", 
    "Opération jours de Naissance", 
    "Prêts", 
    "Autre"
]

REVENUS_CATEGORIES = [
    "Construction", 
    "Culte régulier", 
    "Enfants", 
    "Femme", 
    "Homme", 
    "Jeunes", 
    "Journées", 
    "Projets/Investissement", 
    "Spécieux", 
    "Autre"
]

# DÉPENSES
DEPENSES_TYPES = [
    "Achat", 
    "Affectation", 
    "Aide sociale & solidarité", 
    "Carburant", 
    "Conventions", 
    "Entretien & travaux",
    "Fournitures & petit matériel", 
    "Evénements", 
    "Facture Eau", 
    "Facture Electricité", 
    "Loyers", 
    "Réparations",
    "Salaire", 
    "Salaire Pasteur", 
    "Santé", 
    "Télécom & abonnements",
    "Autre"
]

# EMPLOYÉS
EMPLOYES_FONCTIONS = [
    "Pasteur", 
    "Secrétaire", 
    "Trésorier", 
    "Diacre", 
    "Autre"
]

EMPLOYES_STATUTS = ["Célibataire", "Marié(e)", "Veuve/Veuf"]

# BUDGET
BUDGET_CHARGES_CATEGORIES = [
    "Bureau de Comité",
    "Dépenses pour les Externes",
    "Eglise : Bâtiment et entretien",
    "Elèves pasteurs et Famille",
    "Enfants",
    "Fonctionnement",
    "Pasteur assistant et Famille",
    "Pasteur titulaire et Famille",
    "Personnel gardiens et Chauffeur",
    "Projets et investissements",
    "Remboursement de prêts",
    "Secretariat général et financier",
    "Social et solidarité",
    "Autre (personnalisée)"
]

BUDGET_PRODUITS_CATEGORIES = [
    "Actions de grâce",
    "Appel de fonds",
    "Armée de midi",
    "Dîmes",
    "Dons départementaux",
    "Fête des moissons",
    "Offrandes construction",
    "Offrandes école de Dimanche",
    "Offrandes ordinaires",
    "Opération jours de Naissance",
    "Prêts et financements externes",
    "Autre (personnalisée)"
]

# DIVERS
LISTE_MOIS = [
    "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
    "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
]
