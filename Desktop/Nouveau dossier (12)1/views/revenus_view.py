import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
from config import COLORS, REVENUS_TYPES, REVENUS_CATEGORIES
from pdf_export import ecrire_pdf_revenus
from views.components.date_entry import DateEntry

class RevenusView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="white")
        self.controller = controller
        self.selected_revenu_id = None
        
        # Titre
        titre = ctk.CTkLabel(self, text="Gestion des Revenus",
                             text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)
        
        main_content = ctk.CTkFrame(self, fg_color="white")
        main_content.pack(fill="both", expand=True, padx=20, pady=10)

        form_frame = ctk.CTkFrame(main_content, fg_color=COLORS["fond"], width=400)
        form_frame.pack(side="left", fill="y", padx=(0, 10))
        form_frame.pack_propagate(False)
        
        list_frame = ctk.CTkFrame(main_content, fg_color="white")
        list_frame.pack(side="right", fill="both", expand=True)

        self.creer_formulaire_revenus(form_frame)
        self.creer_liste_revenus(list_frame)

    def creer_formulaire_revenus(self, parent):
        ctk.CTkLabel(parent, text="Nouveau Revenu", text_color=COLORS["texte"],
                     font=("Arial", 20, "bold")).pack(pady=(20, 10))
        form_content = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        form_content.pack(fill="both", expand=True, padx=10, pady=10)

        # Date
        ctk.CTkLabel(form_content, text="Date:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.date_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.date_entry = DateEntry(form_content, variable=self.date_var, width=300)
        self.date_entry.pack(fill="x", pady=(0, 10))

        # Type
        ctk.CTkLabel(form_content, text="Type de revenu:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.revenu_type_var = ctk.StringVar(value="offrande")
        type_combo = ctk.CTkComboBox(form_content, 
                            values=REVENUS_TYPES,
                            variable=self.revenu_type_var, 
                            width=300,
                            height=35,
                            font=("Arial", 11))
        type_combo.pack(fill="x", pady=(0, 10))

        # Catégorie
        ctk.CTkLabel(form_content, text="Catégorie:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.revenu_categorie_var = ctk.StringVar(value="simple")
        categorie_combo = ctk.CTkComboBox(form_content, 
                                 values=REVENUS_CATEGORIES,
                                 variable=self.revenu_categorie_var, 
                                 width=300,
                                 height=35,
                                 font=("Arial", 11))
        categorie_combo.pack(fill="x", pady=(0, 10))

        # Montant
        ctk.CTkLabel(form_content, text="Montant (XOF):", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.revenu_montant_var = ctk.StringVar()
        montant_entry = ctk.CTkEntry(form_content, textvariable=self.revenu_montant_var, placeholder_text="Entrez le montant...", width=300)
        montant_entry.pack(fill="x", pady=(0, 10))
        
        # Description
        ctk.CTkLabel(form_content, text="Description:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.revenu_description_var = ctk.StringVar()
        description_entry = ctk.CTkEntry(form_content, textvariable=self.revenu_description_var, placeholder_text="Description optionnelle...", width=300)
        description_entry.pack(fill="x", pady=(0, 20))

        self.btn_ajouter = ctk.CTkButton(form_content, text="➕ Ajouter le Revenu", command=self.ajouter_revenu_handler,
                                    fg_color=COLORS["success"], hover_color="#219955", font=("Arial", 14, "bold"), height=45)
        self.btn_ajouter.pack(fill="x", pady=10)

        self.btn_annuler = ctk.CTkButton(form_content, text="✨ Nouveau", command=self._reset_form,
                      fg_color=COLORS["secondaire"], hover_color="#5DADE2", font=("Arial", 12), width=80)
        self.btn_annuler.pack(fill="x", pady=5)

    def ajouter_revenu_handler(self):
        try:
            montant_str = self.revenu_montant_var.get().strip()
            if not montant_str:
                raise ValueError("Veuillez entrer un montant")
            
            date_val = self.date_var.get().strip()
            # Validation date
            try:
                datetime.strptime(date_val, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Format de date invalide (AAAA-MM-JJ)")

            if self.selected_revenu_id:
                # Modification
                ok = self.controller.gestion.modifier_revenu(
                    self.selected_revenu_id,
                    self.revenu_type_var.get(),
                    self.revenu_categorie_var.get(), 
                    montant_str,
                    self.revenu_description_var.get(),
                    date_val
                )
                msg_succes = "Revenu modifié avec succès!"
            else:
                # Ajout
                ok = self.controller.gestion.ajouter_revenu(
                    self.revenu_type_var.get(),
                    self.revenu_categorie_var.get(), 
                    montant_str,
                    self.revenu_description_var.get(),
                    date_val
                )
                msg_succes = "Revenu ajouté avec succès!"
            
            if ok:
                messagebox.showinfo("Succès", msg_succes)
                self._reset_form()
                self.actualiser_liste_revenus()
            else:
                messagebox.showerror("Erreur", "Erreur lors de l'opération (voir log)")
                
        except ValueError as ve:
            messagebox.showerror("Erreur", str(ve))

    def _reset_form(self):
        self.selected_revenu_id = None
        self.revenu_montant_var.set("")
        self.revenu_description_var.set("")
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        
        # Reset combos to default
        if REVENUS_TYPES:
            self.revenu_type_var.set(REVENUS_TYPES[0])
        if REVENUS_CATEGORIES:
            self.revenu_categorie_var.set(REVENUS_CATEGORIES[0])
            
        self.btn_ajouter.configure(text="➕ Ajouter le Revenu")

    def creer_liste_revenus(self, parent):
        ctk.CTkLabel(parent, text="Historique des Revenus", text_color=COLORS["texte"],
                    font=("Arial", 20, "bold")).pack(pady=10)
        
        recherche_frame = ctk.CTkFrame(parent, fg_color=COLORS["fond"], corner_radius=10)
        recherche_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(recherche_frame, text="Recherche Avancée", 
                    text_color=COLORS["texte"], font=("Arial", 16, "bold")).pack(pady=10)
        
        # --- Zone des filtres (Scrollable) ---
        filtres_scroll = ctk.CTkScrollableFrame(recherche_frame, fg_color="transparent", height=110, orientation="horizontal")
        filtres_scroll.pack(fill="x", padx=5, pady=5)
        
        # Grid Container
        grid_container = ctk.CTkFrame(filtres_scroll, fg_color="transparent")
        grid_container.pack(fill="x", expand=True)

        # Labels et Inputs (Ligne 0)
        # Col 0: Du
        ctk.CTkLabel(grid_container, text="Du:", text_color=COLORS["texte"]).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.recherche_date_debut_var = ctk.StringVar()
        DateEntry(grid_container, variable=self.recherche_date_debut_var, 
                                    width=110).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # Col 2: Au
        ctk.CTkLabel(grid_container, text="Au:", text_color=COLORS["texte"]).grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.recherche_date_fin_var = ctk.StringVar()
        DateEntry(grid_container, variable=self.recherche_date_fin_var, 
                                    width=110).grid(row=0, column=3, padx=5, pady=5, sticky="w")

        # Col 4: Type
        ctk.CTkLabel(grid_container, text="Type:", text_color=COLORS["texte"]).grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.recherche_type_var = ctk.StringVar(value="Tous")
        ctk.CTkComboBox(grid_container, 
                            values=["Tous"] + REVENUS_TYPES,
                            variable=self.recherche_type_var, 
                            width=140,
                            height=30,
                            font=("Arial", 11)).grid(row=0, column=5, padx=5, pady=5, sticky="w")
        
        # Col 6: Categorie
        ctk.CTkLabel(grid_container, text="Catégorie:", text_color=COLORS["texte"]).grid(row=0, column=6, padx=5, pady=5, sticky="e")
        self.recherche_categorie_var = ctk.StringVar(value="Tous")
        ctk.CTkComboBox(grid_container, 
                                 values=["Tous"] + REVENUS_CATEGORIES,
                                 variable=self.recherche_categorie_var, 
                                 width=160,
                                 height=30,
                                 font=("Arial", 11)).grid(row=0, column=7, padx=5, pady=5, sticky="w")

        # Boutons (Ligne 1) - Alignés sous les champs
        # Search sous Date Debut (Col 1)
        ctk.CTkButton(grid_container, text="🔍 Rechercher", 
                                    command=self.rechercher_revenus,
                                    fg_color=COLORS["principale"], hover_color="#3A80D2",
                                    font=("Arial", 12), height=30, width=110).grid(row=1, column=1, padx=5, pady=10, sticky="w")

        # Tout Afficher sous Date Fin (Col 3)
        ctk.CTkButton(grid_container, text="📊 Tout Afficher", 
                                command=self.actualiser_liste_revenus,
                                fg_color=COLORS["principale"], hover_color="#3A80D2",
                                font=("Arial", 12), height=30, width=110).grid(row=1, column=3, padx=5, pady=10, sticky="w")
        
        # Export sous Type (Col 5)
        ctk.CTkButton(grid_container, text="📄 Export PDF", 
                                    command=self.exporter_revenus_pdf,
                                    fg_color=COLORS["alerte"], hover_color="#C0392B",
                                    font=("Arial", 12), height=30, width=140).grid(row=1, column=5, padx=5, pady=10, sticky="w")

        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        colonnes = ["Date", "Type", "Catégorie", "Montant", "Description"]
        self.revenus_tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=15)
        for col in colonnes:
            self.revenus_tree.heading(col, text=col)
            
            if col == "Date":
                self.revenus_tree.column(col, width=90, stretch=False)
            elif col == "Montant":
                self.revenus_tree.column(col, width=110, stretch=False)  # env. 15 caracteres
            elif col == "Description":
                self.revenus_tree.column(col, width=300, stretch=True)
            else:
                self.revenus_tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.revenus_tree.yview)
        self.revenus_tree.configure(yscrollcommand=scrollbar.set)
        self.revenus_tree.bind("<<TreeviewSelect>>", self.charger_revenu)

        btn_frame = ctk.CTkFrame(table_frame, fg_color="white")
        btn_frame.pack(side="bottom", fill="x", pady=5)
        btn_supprimer = ctk.CTkButton(btn_frame, text="🗑️ Supprimer le revenu sélectionné",
                                    command=self.supprimer_revenu_handler, fg_color=COLORS["alerte"],
                                    hover_color="#C0392B", font=("Arial", 12))
        btn_supprimer.pack(side="left", padx=10)

        self.revenus_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.actualiser_liste_revenus()
        
    def charger_revenu(self, event):
        selection = self.revenus_tree.selection()
        if not selection:
            return
            
        item = self.revenus_tree.item(selection[0])
        tags = item.get("tags", [])
        if not tags or tags[0] in ("total", "espace"):
            return
            
        revenu_id = int(tags[0])
        self.selected_revenu_id = revenu_id
        self.btn_ajouter.configure(text="✏️ Modifier le Revenu")
        
        vals = item["values"]
        # vals = [Date, Type, Categorie, Montant, Description]
        
        date_obj = datetime.strptime(vals[0], "%Y-%m-%d")
        self.revenu_jours_var.set(str(date_obj.day).zfill(2))
        self.revenu_mois_var.set(str(date_obj.month).zfill(2))
        self.revenu_annee_var.set(str(date_obj.year))
        
        self.revenu_type_var.set(vals[1].lower())
        cat = vals[2] if vals[2] != 'N/A' else 'simple'
        self.revenu_categorie_var.set(cat.lower())
        
        montant = vals[3].split()[0].replace(',', '')
        self.revenu_montant_var.set(montant)
        
        self.revenu_description_var.set(vals[4])
            
    def rechercher_revenus(self):
        try:
            date_debut = self.recherche_date_debut_var.get().strip()
            date_fin = self.recherche_date_fin_var.get().strip()
            filtre_type = self.recherche_type_var.get()
            filtre_categorie = self.recherche_categorie_var.get()
            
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

            revenus = self.controller.gestion.get_revenus_periode(debut, fin)
            
            revenus_filtres = []
            for revenu in revenus:
                type_ok = (filtre_type == "Tous" or 
                        revenu['type'].lower() == filtre_type.lower())
                
                cat_revenu = revenu.get('categorie') or 'N/A'
                categorie_ok = (filtre_categorie == "Tous" or 
                            cat_revenu.lower() == filtre_categorie.lower())
                
                if type_ok and categorie_ok:
                    revenus_filtres.append(revenu)
            
            self._afficher_revenus_filtres(revenus_filtres)
            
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

    def _afficher_revenus_filtres(self, revenus):
        for item in self.revenus_tree.get_children():
            self.revenus_tree.delete(item)
        
        total = 0
        for revenu in revenus:
            total += revenu['montant_xof']
        
        for revenu in revenus:
            cat = revenu.get('categorie') or 'N/A'
            self.revenus_tree.insert("", "end", values=(
                revenu['date_transaction'][:10],
                revenu['type'].capitalize(),
                cat.capitalize() if cat != 'N/A' else cat,
                f"{revenu['montant_xof']:,.0f} XOF",
                revenu.get('description', '')
            ), tags=(str(revenu['id']),))
        
        if revenus:
            self.revenus_tree.insert("", "end", values=(
                "", "", "", "", ""
            ), tags=("espace",))
            
            self.revenus_tree.insert("", "end", values=(
                "TOTAL",
                "",
                "",
                f"{total:,.0f} XOF",
                ""
            ), tags=("total",))
        
        self.revenus_tree.tag_configure("total", background=COLORS["principale"], foreground="white", font=('Arial', 10, 'bold'))
        self.revenus_tree.tag_configure("espace", background="white")
            
    def actualiser_liste_revenus(self, event=None):
        self.recherche_date_debut_var.set("")
        self.recherche_date_fin_var.set("")
        self.recherche_type_var.set("Tous")
        self.recherche_categorie_var.set("Tous")
        
        revenus = self.controller.gestion.get_revenus_periode("2000-01-01", "2030-12-31")
        self._afficher_revenus_filtres(revenus)
        
    def supprimer_revenu_handler(self):
        selection = self.revenus_tree.selection()
        if not selection:
            messagebox.showerror("Erreur", "Veuillez sélectionner un revenu à supprimer")
            return
        
        item = self.revenus_tree.item(selection[0])
        valeurs = item['values']
        
        if valeurs[0] == "TOTAL":
             return

        date = valeurs[0]
        type_revenu = valeurs[1]
        montant_str = valeurs[3]
        description = valeurs[4]
        
        try:
            montant_xof = float(montant_str.replace(" XOF", "").replace(",", ""))
            montant_centimes = int(montant_xof * 100)
            
            with sqlite3.connect(self.controller.gestion.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cur = conn.cursor()
                
                cur.execute("""
                    SELECT id FROM revenus 
                    WHERE date_transaction = ? AND LOWER(type) = LOWER(?) AND montant = ?
                """, (date, type_revenu, montant_centimes))
                
                result = cur.fetchone()
                
                if not result and description:
                    cur.execute("""
                        SELECT id FROM revenus 
                        WHERE date_transaction = ? AND LOWER(type) = LOWER(?) AND montant = ? AND description = ?
                    """, (date, type_revenu, montant_centimes, description))
                    result = cur.fetchone()
                
                if not result:
                    cur.execute("""
                        SELECT id FROM revenus 
                        WHERE date_transaction = ? AND montant = ?
                    """, (date, montant_centimes))
                    result = cur.fetchone()
                
                if result:
                    revenu_id = result['id']
                    if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer ce revenu ?"):
                        if self.controller.gestion.supprimer_revenu(revenu_id):
                            messagebox.showinfo("Succès", "Revenu supprimé avec succès!")
                            self.actualiser_liste_revenus()
                        else:
                            messagebox.showerror("Erreur", "Erreur lors de la suppression du revenu")
                else:
                    messagebox.showerror("Erreur", "Revenu non trouvé dans la base de données.")
                    
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la suppression: {e}")
            
    def exporter_revenus_pdf(self):
        try:
            date_debut = self.recherche_date_debut_var.get().strip()
            date_fin = self.recherche_date_fin_var.get().strip()
            filtre_type = self.recherche_type_var.get()
            filtre_categorie = self.recherche_categorie_var.get()
            
            if date_debut and date_fin:
                periode_pdf = f"Période : {date_debut} à {date_fin}"
                debut = self._date_validator(date_debut)
                fin = self._date_validator(date_fin)
                revenus = self.controller.gestion.get_revenus_periode(debut, fin)
            else:
                periode_pdf = "Historique complet"
                revenus = self.controller.gestion.get_revenus_periode("2000-01-01", "2030-12-31")
            
            revenus_filtres = []
            for revenu in revenus:
                type_ok = (filtre_type == "Tous" or 
                        revenu['type'].lower() == filtre_type.lower())
                
                cat_revenu = revenu.get('categorie') or 'N/A'
                categorie_ok = (filtre_categorie == "Tous" or 
                            cat_revenu.lower() == filtre_categorie.lower())
                
                if type_ok and categorie_ok:
                    revenus_filtres.append(revenu)
            
            if not revenus_filtres:
                messagebox.showwarning("Avertissement", "Aucun revenu à exporter avec les filtres actuels")
                return
            
            total_revenus = sum(revenu['montant_xof'] for revenu in revenus_filtres)
            
            transactions_pdf = []
            for revenu in revenus_filtres:
                transactions_pdf.append({
                    'date': revenu['date_transaction'][:10],
                    'type': revenu['type'].capitalize(),
                    'sous_type': revenu.get('categorie') or 'N/A',
                    'categorie': revenu.get('categorie') or 'N/A',
                    'description': revenu.get('description', ''),
                    'montant': revenu['montant_xof']
                })
            
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nom_fichier = f"revenus_{timestamp}.pdf"
            
            chemin_complet = ecrire_pdf_revenus(nom_fichier, transactions_pdf, total_revenus, periode_pdf)
            
            messagebox.showinfo("Succès", f"PDF des revenus exporté avec succès !\n\n"
                                f"Emplacement : {chemin_complet}\n"
                                f"Nombre de revenus : {len(revenus_filtres)}\n"
                                f"Total : {total_revenus:,.0f} XOF")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export PDF : {str(e)}")
