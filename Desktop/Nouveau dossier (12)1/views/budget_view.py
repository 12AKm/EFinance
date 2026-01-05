import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from config import COLORS, BUDGET_CHARGES_CATEGORIES, BUDGET_PRODUITS_CATEGORIES
from pdf_export import ecrire_pdf_budget

class BudgetView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="white")
        self.controller = controller
        
        # Titre
        titre = ctk.CTkLabel(self, text="Gestion du Budget",
                            text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)
        
        main_content = ctk.CTkFrame(self, fg_color="white")
        main_content.pack(fill="both", expand=True, padx=20, pady=10)

        header_frame = ctk.CTkFrame(main_content, fg_color=COLORS["fond"])
        header_frame.pack(fill="x", padx=10, pady=10)
        
        annee_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        annee_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(annee_frame, text="Année budgétaire:", 
                    text_color=COLORS["texte"], font=("Arial", 14, "bold")).pack(side="left", padx=(0, 10))
        
        self.budget_annee_var = ctk.StringVar(value=str(datetime.now().year))
        
        def on_annee_change(*args):
            try:
                annee = int(self.budget_annee_var.get().strip())
                if 2000 <= annee <= 2100:
                    self.charger_budget_annee(show_message=False)
            except ValueError:
                pass
        
        self.budget_annee_var.trace("w", on_annee_change)
        
        annee_entry = ctk.CTkEntry(annee_frame, textvariable=self.budget_annee_var, 
                                width=100, placeholder_text="2024")
        annee_entry.pack(side="left", padx=(0, 20))
        
        # Bouton charger supprimé car le chargement est automatique via le trace sur annee_var


        btn_export = ctk.CTkButton(annee_frame, text="📄 Export PDF", 
                                command=self.exporter_budget_pdf,
                                fg_color=COLORS["alerte"], hover_color="#C0392B",
                                font=("Arial", 12), height=35)
        btn_export.pack(side="left")

        content_tabs = ctk.CTkTabview(main_content, fg_color=COLORS["fond"])
        content_tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        content_tabs.add("Charges")
        content_tabs.add("Produits")
        
        # Init dictionaries
        self.selected_budget_ids = {}
        self.budget_btns = {}
        self.budget_categorie_vars = {}
        self.budget_custom_vars = {}
        self.budget_montant_vars = {}
        self.budget_description_vars = {}

        self.creer_onglet_budget(content_tabs.tab("Charges"), "charge")
        self.creer_onglet_budget(content_tabs.tab("Produits"), "produit")
        
        self.charger_budget_annee(show_message=False)
        self.charger_budget_annee(show_message=False)
    
    def creer_onglet_budget(self, parent, groupe):
        main_frame = ctk.CTkFrame(parent, fg_color="white")
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        form_frame = ctk.CTkFrame(main_frame, fg_color=COLORS["fond"], width=400)
        form_frame.pack(side="left", fill="y", padx=(0, 10))
        form_frame.pack_propagate(False)
        
        list_frame = ctk.CTkFrame(main_frame, fg_color="white")
        list_frame.pack(side="right", fill="both", expand=True)
        
        self.selected_budget_ids[groupe] = None
        self.creer_formulaire_budget(form_frame, groupe)
        self.creer_liste_budget(list_frame, groupe)

    def creer_formulaire_budget(self, parent, groupe):
        titre_groupe = "Charge" if groupe == "charge" else "Produit"
        prefixe = "Nouvelle" if groupe == "charge" else "Nouveau"
        ctk.CTkLabel(parent, text=f"{prefixe} {titre_groupe}", 
                    text_color=COLORS["texte"], font=("Arial", 20, "bold")).pack(pady=20)
        
        form_content = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        form_content.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(form_content, text="Catégorie:", 
                    text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        
        if not hasattr(self, 'budget_categorie_vars'):
            self.budget_categorie_vars = {}
        if not hasattr(self, 'budget_custom_vars'):
            self.budget_custom_vars = {}
        if not hasattr(self, 'budget_montant_vars'):
            self.budget_montant_vars = {}
        if not hasattr(self, 'budget_description_vars'):
            self.budget_description_vars = {}
        if not hasattr(self, 'budget_btns'):
            self.budget_btns = {}
        if not hasattr(self, 'selected_budget_ids'):
            self.selected_budget_ids = {}
        
        self.budget_categorie_vars[groupe] = ctk.StringVar()
        self.budget_custom_vars[groupe] = ctk.StringVar()
        self.budget_montant_vars[groupe] = ctk.StringVar()
        self.budget_description_vars[groupe] = ctk.StringVar()
        
        if groupe == "charge":
            categories = BUDGET_CHARGES_CATEGORIES
        else:
            categories = BUDGET_PRODUITS_CATEGORIES
        
        categorie_combo = ctk.CTkComboBox(form_content, values=categories, 
                                        variable=self.budget_categorie_vars[groupe],
                                        width=300, height=35, font=("Arial", 11))
        categorie_combo.pack(fill="x", pady=(0, 10))

        custom_entry = ctk.CTkEntry(form_content, textvariable=self.budget_custom_vars[groupe],
                                placeholder_text="Nom de la catégorie personnalisée...",
                                width=300)
        custom_entry.pack(fill="x", pady=(0, 10))
        custom_entry.pack_forget()

        def create_categorie_callback(current_groupe):
            def on_categorie_change(*args):
                if (current_groupe in self.budget_categorie_vars and 
                    self.budget_categorie_vars[current_groupe].get() == "Autre (personnalisée)"):
                    custom_entry.pack(fill="x", pady=(0, 10))
                else:
                    custom_entry.pack_forget()
            return on_categorie_change
        
        categorie_callback = create_categorie_callback(groupe)
        self.budget_categorie_vars[groupe].trace("w", categorie_callback)

        ctk.CTkLabel(form_content, text="Montant (XOF):", 
                    text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        
        montant_entry = ctk.CTkEntry(form_content, textvariable=self.budget_montant_vars[groupe],
                                    placeholder_text="Entrez le montant...", width=300)
        montant_entry.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(form_content, text="Description:", 
                    text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        
        description_entry = ctk.CTkEntry(form_content, textvariable=self.budget_description_vars[groupe],
                                        placeholder_text="Description optionnelle...", width=300)
        description_entry.pack(fill="x", pady=(0, 20))

        self.budget_btns[groupe] = ctk.CTkButton(form_content, 
                                text=f"➕ Ajouter {titre_groupe}",
                                command=lambda: self.ajouter_budget_handler(groupe),
                                fg_color=COLORS["success"] if groupe == "produit" else COLORS["alerte"],
                                hover_color="#219955" if groupe == "produit" else "#C0392B",
                                font=("Arial", 14, "bold"), height=45)
        self.budget_btns[groupe].pack(fill="x", pady=10)

        ctk.CTkButton(form_content, text="✨ Nouveau", command=lambda: self._reset_form(groupe),
                      fg_color=COLORS["secondaire"], hover_color="#5DADE2", font=("Arial", 12), width=80).pack(fill="x", pady=5)
    
    def creer_liste_budget(self, parent, groupe):
        titre_groupe = "Charges" if groupe == "charge" else "Produits"
        ctk.CTkLabel(parent, text=f"Budget {titre_groupe}", 
                    text_color=COLORS["texte"], font=("Arial", 20, "bold")).pack(pady=10)
        
        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        colonnes = ["Catégorie", "Montant", "Description"]
        
        if groupe == "charge":
            self.charges_tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=12)
            tree = self.charges_tree
        else:
            self.produits_tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=12)
            tree = self.produits_tree
        
        for col in colonnes:
            tree.heading(col, text=col)
            if col == "Catégorie":
                tree.column(col, width=200)
            elif col == "Montant":
                tree.column(col, width=110, anchor="center", stretch=False)
            elif col == "Description":
                tree.column(col, width=300, stretch=True)
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Binding selection
        tree.bind("<<TreeviewSelect>>", lambda e: self.charger_budget(e, groupe))

        btn_frame = ctk.CTkFrame(table_frame, fg_color="white")
        btn_frame.pack(side="bottom", fill="x", pady=5)
        
        ctk.CTkButton(btn_frame, text="🗑️ Supprimer la ligne sélectionnée",
                    command=lambda: self.supprimer_budget_handler(groupe),
                    fg_color=COLORS["alerte"], hover_color="#C0392B", 
                    font=("Arial", 12)).pack(side="left", padx=10)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def charger_budget(self, event, groupe):
        if groupe == "charge":
            tree = self.charges_tree
        else:
            tree = self.produits_tree
            
        selection = tree.selection()
        if not selection:
            return
            
        item = tree.item(selection[0])
        tags = item.get("tags", [])
        if not tags or tags[0] in ("total", "espace"):
            return
            
        budget_id = int(tags[0])
        self.selected_budget_ids[groupe] = budget_id
        
        titre_groupe = "Charge" if groupe == "charge" else "Produit"
        self.budget_btns[groupe].configure(text=f"✏️ Modifier {titre_groupe}")
        
        vals = item["values"]
        # vals = [Categorie, Montant, Description]
        
        cat = vals[0]
        # Check standard categories
        if groupe == "charge":
            cats = BUDGET_CHARGES_CATEGORIES
        else:
            cats = BUDGET_PRODUITS_CATEGORIES
            
        if cat in cats:
            self.budget_categorie_vars[groupe].set(cat)
        else:
            self.budget_categorie_vars[groupe].set("Autre (personnalisée)")
            self.budget_custom_vars[groupe].set(cat)
            
        montant = vals[1].split()[0].replace(',', '')
        self.budget_montant_vars[groupe].set(montant)
        
        self.budget_description_vars[groupe].set(vals[2])

    def charger_budget_annee(self, show_message=False):
        try:
            annee = int(self.budget_annee_var.get().strip())
            if annee < 2000 or annee > 2100:
                raise ValueError("L'année doit être entre 2000 et 2100")
            
            budgets = self.controller.gestion.get_budgets_annee(annee)
            
            for tree in [self.charges_tree, self.produits_tree]:
                if tree is not None:
                    for item in tree.get_children():
                        tree.delete(item)
            
            charges_total = 0
            produits_total = 0
            
            for budget in budgets:
                montant_xof = budget['montant_xof']
                
                if budget['groupe'] == 'charge' and self.charges_tree is not None:
                    self.charges_tree.insert("", "end", values=(
                        budget['categorie'],
                        f"{montant_xof:,.0f} XOF",
                        budget.get('description', '')
                    ), tags=(str(budget['id']),))
                    charges_total += montant_xof
                elif budget['groupe'] == 'produit' and self.produits_tree is not None:
                    self.produits_tree.insert("", "end", values=(
                        budget['categorie'],
                        f"{montant_xof:,.0f} XOF", 
                        budget.get('description', '')
                    ), tags=(str(budget['id']),))
                    produits_total += montant_xof
            
            if self.charges_tree is not None and self.charges_tree.get_children():
                self.charges_tree.insert("", "end", values=("", "", ""), tags=("espace",))
                self.charges_tree.insert("", "end", values=(
                    "TOTAL CHARGES", 
                    f"{charges_total:,.0f} XOF", 
                    ""
                ), tags=("total",))
            
            if self.produits_tree is not None and self.produits_tree.get_children():
                self.produits_tree.insert("", "end", values=("", "", ""), tags=("espace",))
                self.produits_tree.insert("", "end", values=(
                    "TOTAL PRODUITS",
                    f"{produits_total:,.0f} XOF",
                    ""
                ), tags=("total",))
            
            if self.charges_tree is not None:
                self.charges_tree.tag_configure("total", background=COLORS["principale"], foreground="white", 
                                            font=('Arial', 10, 'bold'))
                self.charges_tree.tag_configure("espace", background="white")
            
            if self.produits_tree is not None:
                self.produits_tree.tag_configure("total", background=COLORS["principale"], foreground="white", 
                                            font=('Arial', 10, 'bold'))
                self.produits_tree.tag_configure("espace", background="white")
            
            if show_message:
                total_budget = charges_total + produits_total
                messagebox.showinfo("Budget chargé", 
                                f"Budget {annee} chargé !\n\n"
                                f"Total Charges: {charges_total:,.0f} XOF\n"
                                f"Total Produits: {produits_total:,.0f} XOF\n"
                                f"Total Budgétaire: {total_budget:,.0f} XOF")
            
        except ValueError as e:
            if show_message:
                messagebox.showerror("Erreur", f"Année invalide: {e}")
        except Exception as e:
            if show_message:
                messagebox.showerror("Erreur", f"Erreur lors du chargement: {e}")
            
    def ajouter_budget_handler(self, groupe):
        try:
            annee = int(self.budget_annee_var.get().strip())
            if annee < 2000 or annee > 2100:
                raise ValueError("L'année doit être entre 2000 et 2100")
            
            categorie = self.budget_categorie_vars[groupe].get().strip()
            if not categorie:
                raise ValueError("Veuillez sélectionner une catégorie")
            
            if categorie == "Autre (personnalisée)":
                custom_cat = self.budget_custom_vars[groupe].get().strip()
                if not custom_cat:
                    raise ValueError("Veuillez saisir le nom de la catégorie personnalisée")
                categorie = custom_cat
            
            montant = self.budget_montant_vars[groupe].get().strip()
            if not montant:
                raise ValueError("Veuillez saisir un montant")
            
            description = self.budget_description_vars[groupe].get().strip()
            
            budget_id = self.selected_budget_ids.get(groupe)
            
            if budget_id:
                # Modif
                if self.controller.gestion.modifier_budget(budget_id, groupe, categorie, montant, annee, description):
                    messagebox.showinfo("Succès", "Budget modifié avec succès!")
                    self._reset_form(groupe)
                    self.charger_budget_annee()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la modification")
            else:
                # Ajout
                if self.controller.gestion.ajouter_budget(groupe, categorie, montant, annee, description):
                    messagebox.showinfo("Succès", "Budget ajouté avec succès!")
                    self._reset_form(groupe)
                    self.charger_budget_annee()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de l'ajout du budget")
                
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")

    def _reset_form(self, groupe):
        self.selected_budget_ids[groupe] = None
        titre_groupe = "Charge" if groupe == "charge" else "Produit"
        self.budget_btns[groupe].configure(text=f"➕ Ajouter {titre_groupe}")
        
        self.budget_montant_vars[groupe].set("")
        self.budget_description_vars[groupe].set("")
        self.budget_custom_vars[groupe].set("")
        # Reset defaults if needed, or leave category as is
        
            
    def supprimer_budget_handler(self, groupe):
        try:
            if groupe == "charge":
                tree = self.charges_tree
            else:
                tree = self.produits_tree
                
            selection = tree.selection()
            if not selection:
                messagebox.showerror("Erreur", "Veuillez sélectionner un budget à supprimer")
                return
            
            item = tree.item(selection[0])
            tags = item.get('tags', [])
            
            if "total" in tags or "espace" in tags:
                messagebox.showerror("Erreur", "Impossible de supprimer la ligne TOTAL")
                return
            
            budget_id = int(tags[0]) if tags else None
            if not budget_id:
                messagebox.showerror("Erreur", "ID du budget non trouvé")
                return
            
            valeurs = item['values']
            if messagebox.askyesno("Confirmation", 
                                f"Êtes-vous sûr de vouloir supprimer ce budget ?\n\n"
                                f"Catégorie: {valeurs[0]}\n"
                                f"Montant: {valeurs[1]}"):
                if self.controller.gestion.supprimer_budget(budget_id):
                    messagebox.showinfo("Succès", "Budget supprimé avec succès!")
                    self._reset_form(groupe)
                    self.charger_budget_annee()
                else:
                    messagebox.showerror("Erreur", "Erreur lors de la suppression du budget")
                    
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la suppression: {e}")

    def exporter_budget_pdf(self):
        try:
            annee = int(self.budget_annee_var.get().strip())
            if annee < 2000 or annee > 2100:
                raise ValueError("L'année doit être entre 2000 et 2100")
            
            budgets = self.controller.gestion.get_budgets_annee(annee)
            totaux = self.controller.gestion.get_totaux_budget_annee(annee)
            
            if not budgets:
                messagebox.showwarning("Avertissement", f"Aucun budget trouvé pour l'année {annee}")
                return
            
            charges_data = []
            produits_data = []
            
            for budget in budgets:
                item = {
                    'categorie': budget['categorie'],
                    'description': budget.get('description', ''),
                    'montant': budget['montant_xof']
                }
                if budget['groupe'] == 'charge':
                    charges_data.append(item)
                else:
                    produits_data.append(item)
            
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nom_fichier = f"budget_{annee}_{timestamp}.pdf"
            
            chemin_complet = ecrire_pdf_budget(nom_fichier, charges_data, produits_data, totaux, annee)
            
            messagebox.showinfo("Succès", f"Budget {annee} exporté avec succès !\n\n"
                                f"Emplacement: {chemin_complet}\n"
                                f"Total Charges: {totaux['total_charges']:,.0f} XOF\n"
                                f"Total Produits: {totaux['total_produits']:,.0f} XOF\n"
                                f"Total Budgétaire: {totaux['total_budget']:,.0f} XOF")
            
        except ValueError as e:
            messagebox.showerror("Erreur", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export PDF: {e}")

    def configurer_bindings_budget(self):
        if hasattr(self, 'charges_tree'):
            self.charges_tree.bind("<Double-1>", lambda e: self.on_budget_click(e, "charge"))
        if hasattr(self, 'produits_tree'):
            self.produits_tree.bind("<Double-1>", lambda e: self.on_budget_click(e, "produit"))

    def on_budget_click(self, event, groupe):
        if groupe == "charge":
            tree = self.charges_tree
        else:
            tree = self.produits_tree
            
        item = tree.identify_row(event.y)
        column = tree.identify_column(event.x)
        
        if item and column == "#4":
            self.supprimer_budget_handler(groupe)
