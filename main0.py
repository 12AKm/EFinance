import customtkinter as ctk
from tkinter import messagebox
import logging

# Configuration du logging
logging.basicConfig(
    filename='efinance.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)

from back import GestionFinances
from config import COLORS
from views.dashboard_view import DashboardView
from views.revenus_view import RevenusView
from views.depenses_view import DepensesView
from views.employes_view import EmployesView
from views.dimes_view import DimesView
from views.budget_view import BudgetView
from views.rapports_view import RapportsView

class FinanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("EFinance - Gestion Eglise")
        self.geometry("1920x1080")
        self.after(0, lambda: self.state('zoomed'))
        
        # Configuration du thème
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")
        
        # Initialisation Gestionnaire
        try:
            self.gestion = GestionFinances()
        except Exception as e:
            messagebox.showerror("Erreur Fatale", f"Impossible d'initialiser la base de données: {e}")
            self.destroy()
            return

        # Configuration de la grille principale
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Création de l'interface
        self.creer_sidebar()
        
        # Zone de contenu principal
        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["blanc"])
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        
        # Système de cache des vues
        self.views_cache = {}
        self.current_view = None
        
        # Chargement différé: charger uniquement le dashboard au démarrage
        log.info("Chargement rapide du dashboard...")
        self._load_view('dashboard')
        
        # Afficher le tableau de bord par défaut
        self.afficher_tableau_bord()
        
        # Pré-charger les autres vues en arrière-plan (après 100ms)
        self.after(100, self._preload_remaining_views)
    
    def _load_view(self, view_name):
        """Charge une vue spécifique à la demande"""
        if view_name in self.views_cache:
            return  # Déjà chargée
        
        log.info(f"Chargement de {view_name}...")
        
        # Dictionnaire des classes de vues
        view_classes = {
            'dashboard': DashboardView,
            'revenus': RevenusView,
            'depenses': DepensesView,
            'employes': EmployesView,
            'dimes': DimesView,
            'budget': BudgetView,
            'rapports': RapportsView
        }
        
        # Créer la vue
        ViewClass = view_classes[view_name]
        self.views_cache[view_name] = ViewClass(self.content_frame, self)
        self.views_cache[view_name].pack_forget()
    
    def _preload_remaining_views(self):
        """Pré-charge progressivement les vues restantes en arrière-plan"""
        log.info("Pré-chargement des vues en arrière-plan...")
        
        # Ordre de priorité (vues les plus utilisées en premier)
        views_to_load = ['revenus', 'depenses', 'dimes', 'employes', 'budget', 'rapports']
        
        for i, view_name in enumerate(views_to_load):
            # Charger avec un délai progressif pour ne pas bloquer l'interface
            delay = i * 150  # 150ms entre chaque vue
            self.after(delay, lambda v=view_name: self._load_view(v))
    
    def _show_view(self, view_name):
        """Affiche une vue depuis le cache (charge à la demande si nécessaire)"""
        # Charger la vue si pas encore en cache
        if view_name not in self.views_cache:
            self._load_view(view_name)
        
        # Cacher la vue actuelle
        if self.current_view is not None:
            self.current_view.pack_forget()
        
        # Afficher la nouvelle vue
        view = self.views_cache[view_name]
        view.pack(fill="both", expand=True)
        self.current_view = view

    def creer_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=COLORS["principale"])
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(8, weight=1)

        titre = ctk.CTkLabel(self.sidebar_frame, text="EFinance", 
                             font=ctk.CTkFont(size=24, weight="bold"), text_color="white")
        titre.grid(row=0, column=0, padx=20, pady=(20, 10))

        boutons = [
            ("Tableau de Bord", self.afficher_tableau_bord),
            ("Revenus", self.afficher_revenus),
            ("Dépenses", self.afficher_depenses),
            ("Employés", self.afficher_employes),
            ("Dîmes", self.afficher_dimes),
            ("Budget", self.afficher_budget),
            ("Rapports", self.afficher_rapports)
        ]

        for i, (texte, commande) in enumerate(boutons, start=1):
            btn = ctk.CTkButton(self.sidebar_frame, text=texte, command=commande,
                                fg_color="transparent", text_color="white", hover_color=COLORS["secondaire"],
                                anchor="w", font=("Arial", 16))
            btn.grid(row=i, column=0, padx=20, pady=10, sticky="ew")

        # Version
        lbl_version = ctk.CTkLabel(self.sidebar_frame, text="v2.5.0", text_color="white")
        lbl_version.grid(row=9, column=0, padx=20, pady=20)

    # Méthodes de navigation (maintenant instantanées)
    def afficher_tableau_bord(self):
        self._show_view('dashboard')

    def afficher_revenus(self):
        self._show_view('revenus')

    def afficher_depenses(self):
        self._show_view('depenses')

    def afficher_employes(self):
        self._show_view('employes')

    def afficher_dimes(self):
        self._show_view('dimes')

    def afficher_budget(self):
        self._show_view('budget')

    def afficher_rapports(self):
        self._show_view('rapports')

if __name__ == "__main__":
    app = FinanceApp()
    app.mainloop()