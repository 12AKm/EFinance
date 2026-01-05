import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from config import COLORS
from datetime import datetime
from views.components.date_entry import DateEntry
from pdf_export import ecrire_pdf

class RapportsView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=COLORS["blanc"])
        self.controller = controller
        
        self.rapport_date_debut_var = ctk.StringVar()
        self.rapport_date_fin_var = ctk.StringVar()
        
        self.creer_widgets()

    def creer_widgets(self):
        # Titre
        titre = ctk.CTkLabel(self, text="Rapports & Historique", 
                            text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)

        main_content = ctk.CTkFrame(self, fg_color="white")
        main_content.pack(fill="both", expand=True, padx=20, pady=10)

        # Zone Recherche
        recherche_frame = ctk.CTkFrame(main_content, fg_color=COLORS["fond"], corner_radius=10)
        recherche_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(recherche_frame, text="Recherche par Période", 
                    text_color=COLORS["texte"], font=("Arial", 16, "bold")).pack(pady=10)
        
        filtres_ligne = ctk.CTkFrame(recherche_frame, fg_color="transparent")
        filtres_ligne.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(filtres_ligne, text="Du:", text_color=COLORS["texte"]).pack(side="left", padx=(0, 5))
        DateEntry(filtres_ligne, variable=self.rapport_date_debut_var, width=120).pack(side="left", padx=(0, 15))
        
        ctk.CTkLabel(filtres_ligne, text="Au:", text_color=COLORS["texte"]).pack(side="left", padx=(0, 5))
        DateEntry(filtres_ligne, variable=self.rapport_date_fin_var, width=120).pack(side="left", padx=(0, 20))
        
        btn_rechercher = ctk.CTkButton(filtres_ligne, text="🔍 Rechercher", 
                                    command=self.rechercher_rapports,
                                    fg_color=COLORS["principale"], hover_color="#3A80D2",
                                    font=("Arial", 12), height=35, width=120)
        btn_rechercher.pack(side="left", padx=(0, 10))
        
        btn_tout = ctk.CTkButton(filtres_ligne, text="📊 Tout Afficher", 
                                command=self.actualiser_liste_rapports,
                                fg_color=COLORS["principale"], hover_color="#3A80D2",
                                font=("Arial", 12), height=35, width=120)
        btn_tout.pack(side="left", padx=(0, 10))
        
        btn_export_pdf = ctk.CTkButton(filtres_ligne, text="📄 Export PDF", 
                                    command=self.exporter_rapport_pdf,
                                    fg_color=COLORS["alerte"], hover_color="#C0392B",
                                    font=("Arial", 12), height=35, width=120)
        btn_export_pdf.pack(side="left")

        # Table
        table_frame = ctk.CTkFrame(main_content, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        colonnes = ["Date", "Type", "Catégorie", "Revenus", "Dépenses", "Description"]
        self.rapports_tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=15)
        for col in colonnes:
            self.rapports_tree.heading(col, text=col)
            if col == "Date":
                self.rapports_tree.column(col, width=90, anchor="center", stretch=False)
            elif col in ["Revenus", "Dépenses"]:
                self.rapports_tree.column(col, width=110, anchor="center", stretch=False) 
            elif col == "Description":
                self.rapports_tree.column(col, width=300, anchor="w", stretch=True)
            else:
                self.rapports_tree.column(col, width=100, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.rapports_tree.yview)
        self.rapports_tree.configure(yscrollcommand=scrollbar.set)
        
        self.rapports_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.actualiser_liste_rapports()

    def _get_rapport_data(self, debut, fin):
        revenus = self.controller.gestion.get_revenus_periode(debut, fin)
        depenses = self.controller.gestion.get_depenses_periode(debut, fin)
        
        transactions = []
        for r in revenus:
            r['type_trans'] = 'revenu'
            transactions.append(r)
        for d in depenses:
            d['type_trans'] = 'depense'
            transactions.append(d)
            
        # Tri par date décroissante
        transactions.sort(key=lambda x: x['date_transaction'], reverse=True)
        
        total_revenus = sum(r['montant_xof'] for r in revenus)
        total_depenses = sum(d['montant_xof'] for d in depenses)
        
        return {
            'transactions': transactions,
            'total_revenus': total_revenus,
            'total_depenses': total_depenses,
            'solde': total_revenus - total_depenses
        }

    def rechercher_rapports(self):
        try:
            date_debut = self.rapport_date_debut_var.get().strip()
            date_fin = self.rapport_date_fin_var.get().strip()
            
            if date_debut and date_fin:
                debut = self._date_validator(date_debut)
                fin = self._date_validator(date_fin)
                if debut > fin:
                    raise ValueError("La date de début doit être avant la date de fin")
            elif date_debut and not date_fin:
                raise ValueError("Veuillez spécifier une date de fin")
            elif not date_debut and date_fin:
                raise ValueError("Veuillez spécifier une date de début")
            else:
                debut = "2000-01-01"
                fin = "2030-12-31"

            rapport = self._get_rapport_data(debut, fin)
            self._afficher_rapport_filtre(rapport)
            
        except ValueError as ve:
            messagebox.showerror("Erreur", str(ve))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la recherche: {e}")

    def _date_validator(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            raise ValueError("Format de date invalide. Utilisez AAAA-MM-JJ")

    def actualiser_liste_rapports(self):
        self.rapport_date_debut_var.set("")
        self.rapport_date_fin_var.set("")
        rapport = self._get_rapport_data("2000-01-01", "2030-12-31")
        self._afficher_rapport_filtre(rapport)

    def _afficher_rapport_filtre(self, rapport):
        for item in self.rapports_tree.get_children():
            self.rapports_tree.delete(item)
        
        transactions = rapport['transactions']
        total_revenus = rapport['total_revenus']
        total_depenses = rapport['total_depenses']
        solde = rapport['solde']
        
        for trans in transactions:
            montant_rev = f"{trans['montant_xof']:,.0f} XOF" if trans['type_trans'] == 'revenu' else ""
            montant_dep = f"{trans['montant_xof']:,.0f} XOF" if trans['type_trans'] == 'depense' else ""
            
            cat = trans.get('categorie') or trans.get('nom_employe_libre') or ""
            if 'prenom' in trans and trans['prenom']:
                cat = f"{trans['prenom']} {trans['nom']}"
            
            self.rapports_tree.insert("", "end", values=(
                trans['date_transaction'][:10],
                trans['type'].capitalize(),
                cat,
                montant_rev,
                montant_dep,
                trans.get('description', '')
            ))
            
        if transactions:
            self.rapports_tree.insert("", "end", values=("", "", "", "", "", ""), tags=("espace",))
            self.rapports_tree.insert("", "end", values=(
                "TOTAUX", "", "", 
                f"{total_revenus:,.0f} XOF",
                f"{total_depenses:,.0f} XOF",
                ""
            ), tags=("total",))
            
            self.rapports_tree.insert("", "end", values=(
                "SOLDE", "", "",
                f"{solde:,.0f} XOF",
                "",
                ""
            ), tags=("solde",))
            
        self.rapports_tree.tag_configure("total", background=COLORS["principale"], foreground="white", font=('Arial', 10, 'bold'))
        self.rapports_tree.tag_configure("solde", background=COLORS["success"] if solde >= 0 else COLORS["alerte"], 
                                    foreground="white", font=('Arial', 11, 'bold'))
        self.rapports_tree.tag_configure("espace", background="white")

    def exporter_rapport_pdf(self):
        try:
            date_debut = self.rapport_date_debut_var.get().strip()
            date_fin = self.rapport_date_fin_var.get().strip()
            
            if date_debut and date_fin:
                periode_pdf = f"Période : {date_debut} à {date_fin}"
                debut = self._date_validator(date_debut)
                fin = self._date_validator(date_fin)
                rapport = self._get_rapport_data(debut, fin)
            else:
                periode_pdf = "Historique complet"
                rapport = self._get_rapport_data("2000-01-01", "2030-12-31")
            
            transactions = rapport['transactions']
            if not transactions:
                messagebox.showwarning("Avertissement", "Aucune transaction à exporter")
                return
            
            transactions_pdf = []
            for trans in transactions:
                cat = trans.get('categorie') or trans.get('nom_employe_libre') or ""
                if 'prenom' in trans and trans['prenom']:
                    cat = f"{trans['prenom']} {trans['nom']}"
                
                transactions_pdf.append({
                    'date': trans['date_transaction'][:10],
                    'type': trans['type'].capitalize(),
                    'sous_type': cat,
                    'description': trans.get('description', ''),
                    'montant': trans['montant_xof']
                })
            
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nom_fichier = f"rapport_global_{timestamp}.pdf"
            
            ecrire_pdf(nom_fichier, transactions_pdf, rapport['total_revenus'], 
                      rapport['total_depenses'], periode_pdf)
            
            messagebox.showinfo("Succès", f"Rapport exporté avec succès !\n\n"
                                f"Fichier: {nom_fichier}\n"
                                f"Solde Période: {rapport['solde']:,.0f} XOF")
            
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export PDF: {e}")

    def refresh(self):
        """Rafraîchit la liste des rapports"""
        self.actualiser_liste_rapports()
