import customtkinter as ctk
from tkinter import ttk
from datetime import datetime
from config import COLORS

class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=COLORS["blanc"])
        self.controller = controller
        
        # Titre
        titre = ctk.CTkLabel(self, text="Tableau de Bord",
                             text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)

        # Stats
        self.creer_stats()
        
        # Transactions
        self.afficher_dernieres_transactions()

    def creer_stats(self):
        # Si le frame des stats existe déjà, on le vide
        if hasattr(self, 'stats_frame'):
            for widget in self.stats_frame.winfo_children():
                widget.destroy()
        else:
            self.stats_frame = ctk.CTkFrame(self, fg_color=COLORS["fond"])
            self.stats_frame.pack(fill="x", padx=20, pady=10)

        stats_revenus = self.controller.gestion.get_statistiques_revenus()
        stats_depenses = self.controller.gestion.get_statistiques_depenses()
        solde_actuel = self.controller.gestion.get_solde_actuel()

        cartes_stats = [
            ("Solde Actuel", f"{solde_actuel:,.0f} XOF", COLORS["principale"]),
            ("Revenus Totaux", f"{stats_revenus['total_general']:,.0f} XOF", COLORS["success"]),
            ("Dépenses Totales", f"{stats_depenses['total_general']:,.0f} XOF", COLORS["alerte"]),
            ("Revenus Ce Mois", f"{stats_revenus['ce_mois']:,.0f} XOF", COLORS["secondaire"])
        ]
        
        cartes_frame = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        cartes_frame.pack(fill="x", padx=10, pady=10)
        
        for i, (titre_c, val, coul) in enumerate(cartes_stats):
            carte = ctk.CTkFrame(cartes_frame, fg_color=coul, corner_radius=10, width=200, height=100)
            carte.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            carte.grid_propagate(False)
            ctk.CTkLabel(carte, text=titre_c, text_color="white", font=("Arial", 14, "bold")).pack(pady=(15, 5))
            ctk.CTkLabel(carte, text=val, text_color="white", font=("Arial", 18, "bold")).pack(pady=5)
        cartes_frame.columnconfigure((0, 1, 2, 3), weight=1)

    def afficher_dernieres_transactions(self):
        # Si le frame des transactions existe déjà, on le vide
        if hasattr(self, 'trans_frame'):
            for widget in self.trans_frame.winfo_children():
                widget.destroy()
        else:
            self.trans_frame = ctk.CTkFrame(self, fg_color="white")
            self.trans_frame.pack(fill="both", expand=True, padx=20, pady=10)

        ctk.CTkLabel(self.trans_frame, text="Dernières Transactions",
                     text_color=COLORS["texte"], font=("Arial", 20, "bold")).pack(pady=10)

        onglets = ctk.CTkTabview(self.trans_frame, fg_color=COLORS["fond"])
        onglets.pack(fill="both", expand=True, padx=10, pady=10)
        onglets.add("Revenus Récents")
        onglets.add("Dépenses Récentes")
        self.creer_table_transactions(onglets.tab("Revenus Récents"), "revenus")
        self.creer_table_transactions(onglets.tab("Dépenses Récentes"), "depenses")

    def creer_table_transactions(self, parent, type_transaction):
        aujourdhui = datetime.now().strftime("%Y-%m-%d")
        debut_mois = datetime.now().replace(day=1).strftime("%Y-%m-%d")
        
        if type_transaction == "revenus":
            data = self.controller.gestion.get_revenus_periode(debut_mois, aujourdhui)
            colonnes = ("Date", "Type", "Catégorie", "Montant", "Description")
        else:
            data = self.controller.gestion.get_depenses_periode(debut_mois, aujourdhui)
            colonnes = ("Date", "Type", "Montant", "Description")

        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Custom.Treeview", background="white", foreground="black",
                        fieldbackground="white", rowheight=25, font=('Arial', 10))
        style.configure("Custom.Treeview.Heading", background=COLORS["principale"], foreground="white",
                        font=('Arial', 11, 'bold'), relief="flat")
        style.map("Custom.Treeview.Heading", background=[('active', '#3A80D2')])

        tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", style="Custom.Treeview", height=8)
        for col in colonnes:
            tree.heading(col, text=col)
            if col == "Date":
                tree.column(col, width=90, anchor="center", stretch=False)
            elif col == "Montant":
                tree.column(col, width=110, anchor="center", stretch=False)
            elif col == "Description":
                tree.column(col, width=300, anchor="w", stretch=True)
            else:
                tree.column(col, width=120, anchor="center")

        for item in data[:10]:
            if type_transaction == "revenus":
                cat = item.get('categorie') or 'N/A'
                tree.insert("", "end", values=(
                    item['date_transaction'][:10],
                    item['type'].capitalize(),
                    cat.capitalize() if cat != 'N/A' else cat,
                    f"{item['montant_xof']:,.0f} XOF",
                    (item.get('description', '') or '')[:30]
                ))
            else:
                tree.insert("", "end", values=(
                    item['date_transaction'][:10],
                    item['type'].capitalize(),
                    f"{item['montant_xof']:,.0f} XOF",
                    (item.get('description', '') or '')[:30]
                ))
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 5))

    def refresh(self):
        """Rafraîchit les données du tableau de bord"""
        self.creer_stats()
        self.afficher_dernieres_transactions()
