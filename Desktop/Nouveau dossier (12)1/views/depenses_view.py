import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
from config import COLORS, DEPENSES_TYPES
from pdf_export import ecrire_pdf_depenses
from views.components.date_entry import DateEntry

class DepensesView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="white")
        self.controller = controller
        self.selected_depense_id = None
        
        # Titre
        titre = ctk.CTkLabel(self, text="Gestion des Dépenses",
                             text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)
        
        main_content = ctk.CTkFrame(self, fg_color="white")
        main_content.pack(fill="both", expand=True, padx=20, pady=10)

        form_frame = ctk.CTkFrame(main_content, fg_color=COLORS["fond"], width=400)
        form_frame.pack(side="left", fill="y", padx=(0, 10))
        form_frame.pack_propagate(False)
        
        list_frame = ctk.CTkFrame(main_content, fg_color="white")
        list_frame.pack(side="right", fill="both", expand=True)

        self.creer_formulaire_depenses(form_frame)
        self.creer_liste_depenses(list_frame)

    def creer_formulaire_depenses(self, parent):
        ctk.CTkLabel(parent, text="Nouvelle Dépense", text_color=COLORS["texte"],
                     font=("Arial", 20, "bold")).pack(pady=(20, 10))
        form_content = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        form_content.pack(fill="both", expand=True, padx=10, pady=10)

        # Date
        ctk.CTkLabel(form_content, text="Date:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.date_var = ctk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.date_entry = DateEntry(form_content, variable=self.date_var, width=300)
        self.date_entry.pack(fill="x", pady=(0, 10))

        # Type
        ctk.CTkLabel(form_content, text="Type de dépense:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.depense_type_var = ctk.StringVar(value="Salaire")
        type_combo = ctk.CTkComboBox(form_content, 
                            values=DEPENSES_TYPES,
                            variable=self.depense_type_var, 
                            width=300,
                            height=35,
                            font=("Arial", 11))
        type_combo.pack(fill="x", pady=(0, 10))

        # Montant
        ctk.CTkLabel(form_content, text="Montant (XOF):", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.depense_montant_var = ctk.StringVar()
        montant_entry = ctk.CTkEntry(form_content, textvariable=self.depense_montant_var, placeholder_text="Entrez le montant...", width=300)
        montant_entry.pack(fill="x", pady=(0, 10))
        
        # Description
        ctk.CTkLabel(form_content, text="Description:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(10, 5))
        self.depense_description_var = ctk.StringVar()
        description_entry = ctk.CTkEntry(form_content, textvariable=self.depense_description_var, placeholder_text="Description de la dépense...", width=300)
        description_entry.pack(fill="x", pady=(0, 20))

        self.btn_ajouter = ctk.CTkButton(form_content, text="💸 Ajouter la Dépense", command=self.ajouter_depense_handler,
                                    fg_color=COLORS["alerte"], hover_color="#C0392B", font=("Arial", 14, "bold"), height=45)
        self.btn_ajouter.pack(fill="x", pady=10)

        self.btn_annuler = ctk.CTkButton(form_content, text="✨ Nouveau", command=self._reset_form,
                      fg_color=COLORS["secondaire"], hover_color="#5DADE2", font=("Arial", 12), width=80)
        self.btn_annuler.pack(fill="x", pady=5)

    def ajouter_depense_handler(self):
        try:
            montant_str = self.depense_montant_var.get().strip()
            if not montant_str:
                raise ValueError("Veuillez entrer un montant")
            
            date_val = self.date_var.get().strip()
            try:
                datetime.strptime(date_val, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Format de date invalide (AAAA-MM-JJ)")

            if self.selected_depense_id:
                # Modification
                ok = self.controller.gestion.modifier_depense(
                    self.selected_depense_id,
                    self.depense_type_var.get(),
                    montant_str,
                    self.depense_description_var.get(),
                    date_val
                )
                msg_succes = "Dépense modifiée avec succès!"
            else:
                # Ajout
                ok = self.controller.gestion.ajouter_depense(
                    self.depense_type_var.get(),
                    montant_str,
                    employe_id=None,
                    description=self.depense_description_var.get(),
                    date_manuelle=date_val
                )
                msg_succes = "Dépense ajoutée avec succès!"
            
            if ok:
                messagebox.showinfo("Succès", msg_succes)
                self._reset_form()
                self.actualiser_liste_depenses()
            else:
                messagebox.showerror("Erreur", "Erreur lors de l'opération (voir log)")
        except ValueError as ve:
            messagebox.showerror("Erreur", str(ve))

    def _reset_form(self):
        self.selected_depense_id = None
        self.depense_montant_var.set("")
        self.depense_description_var.set("")
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        
        # Reset combos to default
        if DEPENSES_TYPES:
            self.depense_type_var.set(DEPENSES_TYPES[0])
            
        self.btn_ajouter.configure(text="💸 Ajouter la Dépense")

    def creer_liste_depenses(self, parent):
        ctk.CTkLabel(parent, text="Historique des Dépenses", text_color=COLORS["texte"],
                    font=("Arial", 20, "bold")).pack(pady=10)

        # --- Filtres (Droite) ---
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
        self.recherche_depense_date_debut_var = ctk.StringVar()
        DateEntry(grid_container, variable=self.recherche_depense_date_debut_var, width=120).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # Col 2: Au
        ctk.CTkLabel(grid_container, text="Au:", text_color=COLORS["texte"]).grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.recherche_depense_date_fin_var = ctk.StringVar()
        DateEntry(grid_container, variable=self.recherche_depense_date_fin_var, width=120).grid(row=0, column=3, padx=5, pady=5, sticky="w")

        # Col 4: Type
        ctk.CTkLabel(grid_container, text="Type:", text_color=COLORS["texte"]).grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.recherche_depense_type_var = ctk.StringVar(value="Tous")
        ctk.CTkComboBox(grid_container, 
                            values=["Tous"] + DEPENSES_TYPES,
                            variable=self.recherche_depense_type_var, 
                            width=140,
                            height=30,
                            font=("Arial", 11)).grid(row=0, column=5, padx=5, pady=5, sticky="w")

        # Boutons (Ligne 1) - Alignés sous les champs
        # Search sous Date Debut (Col 1)
        ctk.CTkButton(grid_container, text="🔍 Rechercher", 
                                    command=self.rechercher_depenses,
                                    fg_color=COLORS["principale"], hover_color="#3A80D2",
                                    font=("Arial", 12), height=30, width=110).grid(row=1, column=1, padx=5, pady=10, sticky="w")
        
        # Reset sous Date Fin (Col 3)
        ctk.CTkButton(grid_container, text="🔄 Tout Afficher", 
                                    command=self.actualiser_liste_depenses,
                                    fg_color=COLORS["secondaire"], hover_color="#5DADE2",
                                    font=("Arial", 12), height=30, width=110).grid(row=1, column=3, padx=5, pady=10, sticky="w")
        
        # Export sous Type (Col 5)
        ctk.CTkButton(grid_container, text="📄 Export PDF", 
                                    command=self.exporter_depenses_pdf,
                                    fg_color=COLORS["alerte"], hover_color="#C0392B",
                                    font=("Arial", 12), height=30, width=140).grid(row=1, column=5, padx=5, pady=10, sticky="w")

        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        colonnes = ["Date", "Type", "Montant", "Description"]
        self.depenses_tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=15)
        for col in colonnes:
            self.depenses_tree.heading(col, text=col)
            
            if col == "Date":
                self.depenses_tree.column(col, width=90, stretch=False)
            elif col == "Montant":
                self.depenses_tree.column(col, width=110, stretch=False)
            elif col == "Description":
                self.depenses_tree.column(col, width=300, stretch=True)
            else:
                self.depenses_tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.depenses_tree.yview)
        self.depenses_tree.configure(yscrollcommand=scrollbar.set)
        self.depenses_tree.bind("<<TreeviewSelect>>", self.charger_depense)

        btn_frame = ctk.CTkFrame(table_frame, fg_color="white")
        btn_frame.pack(side="bottom", fill="x", pady=5)
        btn_supprimer = ctk.CTkButton(btn_frame, text="🗑️ Supprimer la dépense sélectionnée",
                                    command=self.supprimer_depense_handler, fg_color=COLORS["alerte"],
                                    hover_color="#C0392B", font=("Arial", 12))
        btn_supprimer.pack(side="left", padx=10)

        self.depenses_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.actualiser_liste_depenses()
        
    def charger_depense(self, event):
        selection = self.depenses_tree.selection()
        if not selection:
            return
            
        item = self.depenses_tree.item(selection[0])
        tags = item.get("tags", [])
        if not tags or tags[0] in ("total", "espace"):
            return
            
        depense_id = int(tags[0])
        self.selected_depense_id = depense_id
        self.btn_ajouter.configure(text="✏️ Modifier la Dépense")
        
        vals = item["values"]
        # vals = [Date, Type, Montant, Description]
        
        date_obj = datetime.strptime(vals[0], "%Y-%m-%d")
        self.depense_jours_var.set(str(date_obj.day).zfill(2))
        self.depense_mois_var.set(str(date_obj.month).zfill(2))
        self.depense_annee_var.set(str(date_obj.year))
        
        self.depense_type_var.set(vals[1].capitalize())
        
        montant = vals[2].split()[0].replace(',', '')
        self.depense_montant_var.set(montant)
        
        self.depense_description_var.set(vals[3])
        
    def rechercher_depenses(self):
        try:
            date_debut = self.recherche_depense_date_debut_var.get().strip()
            date_fin = self.recherche_depense_date_fin_var.get().strip()
            filtre_type = self.recherche_depense_type_var.get()
            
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

            depenses = self.controller.gestion.get_depenses_periode(debut, fin)
            
            depenses_filtres = []
            for depense in depenses:
                type_ok = (filtre_type == "Tous" or 
                        depense['type'].lower() == filtre_type.lower())
                
                if type_ok:
                    depenses_filtres.append(depense)
            
            self._afficher_depenses_filtres(depenses_filtres)
            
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

    def actualiser_liste_depenses(self, event=None):
        self.recherche_depense_date_debut_var.set("")
        self.recherche_depense_date_fin_var.set("")
        self.recherche_depense_type_var.set("Tous")
        
        depenses = self.controller.gestion.get_depenses_periode("2000-01-01", "2030-12-31")
        self._afficher_depenses_filtres(depenses)
        
    def _afficher_depenses_filtres(self, depenses):
        for item in self.depenses_tree.get_children():
            self.depenses_tree.delete(item)
        
        total = 0
        for depense in depenses:
            total += depense['montant_xof']
        
        for depense in depenses:
            self.depenses_tree.insert("", "end", values=(
                depense['date_transaction'][:10],
                depense['type'].capitalize(),
                f"{depense['montant_xof']:,.0f} XOF",
                depense.get('description', '')
            ), tags=(str(depense['id']),))
        
        if depenses:
            self.depenses_tree.insert("", "end", values=(
                "", "", "", ""
            ), tags=("espace",))
            
            self.depenses_tree.insert("", "end", values=(
                "TOTAL",
                "",
                f"{total:,.0f} XOF",
                ""
            ), tags=("total",))
        
        self.depenses_tree.tag_configure("total", background=COLORS["principale"], foreground="white", font=('Arial', 10, 'bold'))
        self.depenses_tree.tag_configure("espace", background="white")

    def supprimer_depense_handler(self):
        selection = self.depenses_tree.selection()
        if not selection:
            messagebox.showerror("Erreur", "Veuillez sélectionner une dépense à supprimer")
            return
        
        item = self.depenses_tree.item(selection[0])
        valeurs = item['values']
        
        if valeurs[0] == "TOTAL":
            messagebox.showerror("Erreur", "Impossible de supprimer la ligne TOTAL")
            return
        
        date = valeurs[0]
        type_depense = valeurs[1]
        montant_str = valeurs[2]
        
        try:
            montant_xof = float(montant_str.replace(" XOF", "").replace(",", ""))
            montant_centimes = int(montant_xof * 100)
            
            with sqlite3.connect(self.controller.gestion.db_path, timeout=10) as conn:
                conn.row_factory = sqlite3.Row
                cur = conn.cursor()
                
                cur.execute("""
                    SELECT id FROM depenses 
                    WHERE date_transaction = ? AND LOWER(type) = LOWER(?) AND montant = ?
                """, (date, type_depense, montant_centimes))
                
                result = cur.fetchone()
                if result:
                    depense_id = result['id']
                    if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer cette dépense ?"):
                        if self.controller.gestion.supprimer_depense(depense_id):
                            messagebox.showinfo("Succès", "Dépense supprimée avec succès!")
                            self.actualiser_liste_depenses()
                        else:
                            messagebox.showerror("Erreur", "Erreur lors de la suppression de la dépense")
                else:
                    messagebox.showerror("Erreur", "Dépense non trouvée dans la base de données")
                    
        except sqlite3.OperationalError as oe:
            if "locked" in str(oe):
                messagebox.showerror("Erreur", "Base de données temporairement verrouillée. Réessayez dans quelques secondes.")
            else:
                messagebox.showerror("Erreur", f"Erreur base de données: {oe}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la suppression: {e}")
            
    def exporter_depenses_pdf(self):
        try:
            date_debut = self.recherche_depense_date_debut_var.get().strip()
            date_fin = self.recherche_depense_date_fin_var.get().strip()
            filtre_type = self.recherche_depense_type_var.get()
            
            if date_debut and date_fin:
                periode_pdf = f"Période : {date_debut} à {date_fin}"
                debut = self._date_validator(date_debut)
                fin = self._date_validator(date_fin)
                depenses = self.controller.gestion.get_depenses_periode(debut, fin)
            else:
                periode_pdf = "Historique complet"
                depenses = self.controller.gestion.get_depenses_periode("2000-01-01", "2030-12-31")
            
            depenses_filtres = []
            for depense in depenses:
                type_ok = (filtre_type == "Tous" or 
                        depense['type'].lower() == filtre_type.lower())
                
                if type_ok:
                    depenses_filtres.append(depense)
            
            if not depenses_filtres:
                messagebox.showwarning("Avertissement", "Aucune dépense à exporter avec les filtres actuels")
                return
            
            total_depenses = sum(depense['montant_xof'] for depense in depenses_filtres)
            
            transactions_pdf = []
            for depense in depenses_filtres:
                employe = f"{depense.get('prenom', '')} {depense.get('nom', '')}".strip()
                transactions_pdf.append({
                    'date': depense['date_transaction'][:10],
                    'type': depense['type'].capitalize(),
                    'sous_type': employe if employe else depense.get('nom_employe_libre') or 'N/A',
                    'categorie': employe if employe else depense.get('nom_employe_libre') or 'N/A',
                    'description': depense.get('description', ''),
                    'montant': depense['montant_xof']
                })
            
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            nom_fichier = f"depenses_{timestamp}.pdf"
            
            chemin_complet = ecrire_pdf_depenses(nom_fichier, transactions_pdf, total_depenses, periode_pdf)
            
            messagebox.showinfo("Succès", f"PDF des dépenses exporté avec succès !\n\n"
                                f"Emplacement : {chemin_complet}\n"
                                f"Nombre de dépenses : {len(depenses_filtres)}\n"
                                f"Total : {total_depenses:,.0f} XOF")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export PDF : {str(e)}")
