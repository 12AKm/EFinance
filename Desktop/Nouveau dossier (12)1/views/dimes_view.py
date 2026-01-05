import customtkinter as ctk
from tkinter import ttk, messagebox
from config import COLORS, LISTE_MOIS
from datetime import datetime

class DimesView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="white")
        self.controller = controller
        self.selected_dime_id = None
        self.current_year = datetime.now().year
        
        # Titre
        titre = ctk.CTkLabel(self, text="Gestion des Dîmes",
                             text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)
        
        main_content = ctk.CTkFrame(self, fg_color="white")
        main_content.pack(fill="both", expand=True, padx=20, pady=10)

        form_frame = ctk.CTkFrame(main_content, fg_color=COLORS["fond"], width=400)
        form_frame.pack(side="left", fill="y", padx=(0, 10))
        form_frame.pack_propagate(False)
        
        list_frame = ctk.CTkFrame(main_content, fg_color="white")
        list_frame.pack(side="right", fill="both", expand=True)

        self.creer_formulaire_dimes(form_frame)
        self.creer_liste_dimes(list_frame)

    def creer_formulaire_dimes(self, parent):
        ctk.CTkLabel(parent, text="Nouvelle Dîme", text_color=COLORS["texte"],
                     font=("Arial", 20, "bold")).pack(pady=(20, 10))
        
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Nom
        ctk.CTkLabel(scroll_frame, text="Nom:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.nom_var = ctk.StringVar()
        ctk.CTkEntry(scroll_frame, textvariable=self.nom_var, placeholder_text="Nom", width=300).pack(fill="x", pady=(0, 10))

        # Prénom
        ctk.CTkLabel(scroll_frame, text="Prénom:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.prenom_var = ctk.StringVar()
        ctk.CTkEntry(scroll_frame, textvariable=self.prenom_var, placeholder_text="Prénom", width=300).pack(fill="x", pady=(0, 10))

        # Année
        ctk.CTkLabel(scroll_frame, text="Année:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.annee_var = ctk.StringVar(value=str(self.current_year))
        ctk.CTkEntry(scroll_frame, textvariable=self.annee_var, placeholder_text="Année", width=300).pack(fill="x", pady=(0, 10))

        # Mois
        ctk.CTkLabel(scroll_frame, text="Mois:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.mois_var = ctk.StringVar(value=LISTE_MOIS[0])
        ctk.CTkComboBox(scroll_frame, values=LISTE_MOIS, variable=self.mois_var, width=300).pack(fill="x", pady=(0, 10))

        # Semaine
        ctk.CTkLabel(scroll_frame, text="Semaine (numéro):", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.semaine_var = ctk.StringVar()
        ctk.CTkEntry(scroll_frame, textvariable=self.semaine_var, placeholder_text="Ex: 1, 2, 3...", width=300).pack(fill="x", pady=(0, 10))

        # Montant
        ctk.CTkLabel(scroll_frame, text="Montant (XOF):", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.montant_var = ctk.StringVar()
        ctk.CTkEntry(scroll_frame, textvariable=self.montant_var, placeholder_text="Montant", width=300).pack(fill="x", pady=(0, 10))

        # Boutons
        btns_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        btns_frame.pack(fill="x", pady=20)
        
        self.btn_enregistrer = ctk.CTkButton(btns_frame, text="💾 Enregistrer", command=self.sauvegarder_dime_handler,
                                    fg_color=COLORS["principale"], hover_color="#3A80D2", font=("Arial", 14, "bold"), height=40)
        self.btn_enregistrer.pack(side="left", fill="x", expand=True, padx=(0, 5))

        # Bouton caché par défaut
        self.btn_dupliquer = ctk.CTkButton(btns_frame, text="➕ Ajouter", command=self.dupliquer_dime_handler,
                                    fg_color=COLORS["success"], hover_color="#2ECC71", font=("Arial", 12, "bold"), width=80)

        ctk.CTkButton(btns_frame, text="✨ Nouveau", command=self._reset_form,
                      fg_color=COLORS["secondaire"], hover_color="#5DADE2", font=("Arial", 12), width=80).pack(side="right")

    def dupliquer_dime_handler(self):
        """Ajoute une nouvelle entrée basée sur les données du formulaire, sans modifier l'originale"""
        nom = self.nom_var.get().strip()
        prenom = self.prenom_var.get().strip()
        annee_str = self.annee_var.get().strip()
        mois = self.mois_var.get()
        semaine_str = self.semaine_var.get().strip()
        montant_str = self.montant_var.get().strip()

        if not nom or not prenom:
            messagebox.showerror("Erreur", "Veuillez remplir le nom et le prénom")
            return

        try:
            annee = int(annee_str)
        except ValueError:
            messagebox.showerror("Erreur", "L'année doit être un nombre entier")
            return

        if not semaine_str:
            semaine = 0
        else:
            try:
                semaine = int(semaine_str)
            except ValueError:
                messagebox.showerror("Erreur", "La semaine doit être un nombre entier")
                return

        if not montant_str:
            messagebox.showerror("Erreur", "Veuillez entrer un montant")
            return

        # Appel direct à l'ajout (ignorer self.selected_dime_id)
        if self.controller.gestion.ajouter_dime(nom, prenom, mois, semaine, montant_str, annee):
            messagebox.showinfo("Succès", "Nouvelle dîme ajoutée avec succès!")
            self._reset_form()
            self.actualiser_liste_dimes()
        else:
            messagebox.showerror("Erreur", "Erreur lors de l'enregistrement")

    def sauvegarder_dime_handler(self):
        nom = self.nom_var.get().strip()
        prenom = self.prenom_var.get().strip()
        annee_str = self.annee_var.get().strip()
        mois = self.mois_var.get()
        semaine_str = self.semaine_var.get().strip()
        montant_str = self.montant_var.get().strip()

        if not nom or not prenom:
            messagebox.showerror("Erreur", "Veuillez remplir le nom et le prénom")
            return

        try:
            annee = int(annee_str)
        except ValueError:
            messagebox.showerror("Erreur", "L'année doit être un nombre entier")
            return

        if not semaine_str:
            semaine = 0
        else:
            try:
                semaine = int(semaine_str)
            except ValueError:
                messagebox.showerror("Erreur", "La semaine doit être un nombre entier")
                return

        if not montant_str:
            messagebox.showerror("Erreur", "Veuillez entrer un montant")
            return

        if self.selected_dime_id:
            ok = self.controller.gestion.modifier_dime(self.selected_dime_id, nom, prenom, mois, semaine, montant_str, annee)
            msg = "Dîme modifiée avec succès!"
        else:
            ok = self.controller.gestion.ajouter_dime(nom, prenom, mois, semaine, montant_str, annee)
            msg = "Dîme ajoutée avec succès!"

        if ok:
            messagebox.showinfo("Succès", msg)
            self._reset_form()
            self.actualiser_liste_dimes()
        else:
            messagebox.showerror("Erreur", "Erreur lors de l'enregistrement")

    def _reset_form(self):
        self.selected_dime_id = None
        self.btn_enregistrer.configure(text="💾 Enregistrer")
        self.btn_dupliquer.pack_forget() # Cacher le bouton ajouter/dupliquer
        self.nom_var.set("")
        self.prenom_var.set("")
        self.annee_var.set(str(self.current_year))
        self.mois_var.set(LISTE_MOIS[0])
        self.semaine_var.set("")
        self.montant_var.set("")

    def creer_liste_dimes(self, parent):
        # Filtres
        # Filtres (Scrollable Single Line)
        filtre_scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent", height=60, orientation="horizontal")
        filtre_scroll.pack(fill="x", padx=10, pady=10)
        
        filtre_frame = ctk.CTkFrame(filtre_scroll, fg_color=COLORS["fond"])
        filtre_frame.pack(fill="x", expand=True)

        ctk.CTkLabel(filtre_frame, text="Rechercher (Nom/Prénom):", text_color=COLORS["texte"]).pack(side="left", padx=5)
        self.recherche_nom_var = ctk.StringVar()
        ctk.CTkEntry(filtre_frame, textvariable=self.recherche_nom_var, width=200, placeholder_text="Nom ou Prénom...").pack(side="left", padx=5)
        
        ctk.CTkLabel(filtre_frame, text="Année:", text_color=COLORS["texte"]).pack(side="left", padx=5)
        self.filtre_annee_var = ctk.StringVar(value="")
        ctk.CTkEntry(filtre_frame, textvariable=self.filtre_annee_var, width=80, placeholder_text="Toutes").pack(side="left", padx=5)

        ctk.CTkLabel(filtre_frame, text="Mois:", text_color=COLORS["texte"]).pack(side="left", padx=5)
        self.filtre_mois_var = ctk.StringVar(value="Tous")
        ctk.CTkComboBox(filtre_frame, values=["Tous"] + LISTE_MOIS, variable=self.filtre_mois_var, width=120).pack(side="left", padx=5)
        
        ctk.CTkButton(filtre_frame, text="🔍 Filtrer", command=self.actualiser_liste_dimes,
                      fg_color=COLORS["principale"], width=100).pack(side="left", padx=10)

        # Tableau
        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Bouton supprimer (Positionné avant le treeview pour garantir sa place en bas)
        btn_frame = ctk.CTkFrame(table_frame, fg_color="white")
        btn_frame.pack(side="bottom", fill="x", pady=5)
        ctk.CTkButton(btn_frame, text="🗑️ Supprimer", command=self.supprimer_dime_handler,
                      fg_color=COLORS["alerte"], hover_color="#C0392B", width=100).pack(side="left", padx=10)

        colonnes = ["Nom & Prénom", "Année", "Mois", "Semaine", "Montant (XOF)"]
        self.tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=15)
        
        largeurs = [200, 80, 100, 80, 100]
        for i, col in enumerate(colonnes):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=largeurs[i])

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.charger_dime)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Configuration des tags pour le style
        self.tree.tag_configure("total", background=COLORS["principale"], foreground="white", font=('Arial', 10, 'bold'))
        self.tree.tag_configure("espace", background="white")

        self.actualiser_liste_dimes()

    def actualiser_liste_dimes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        dimes = self.controller.gestion.get_dimes()
        
        recherche = self.recherche_nom_var.get().lower().strip()
        filtre_annee = self.filtre_annee_var.get().strip()
        filtre_mois = self.filtre_mois_var.get()
        
        total = 0
        dimes_filtrees = []
        
        for d in dimes:
            nom_complet = f"{d['nom']} {d['prenom']}".lower()
            match_nom = recherche in nom_complet
            match_mois = (filtre_mois == "Tous" or d['mois'] == filtre_mois)
            match_annee = (not filtre_annee or str(d.get('annee', '')) == filtre_annee)
            
            if match_nom and match_mois and match_annee:
                dimes_filtrees.append(d)
                total += d['montant_xof']
        
        # Affichage des données
        for d in dimes_filtrees:
            semaine_aff = d['semaine'] if d['semaine'] != 0 else ""
            self.tree.insert("", "end", values=[
                f"{d['nom']} {d['prenom']}",
                d.get('annee', ''),
                d['mois'],
                semaine_aff,
                f"{d['montant_xof']:,.0f}".replace(",", " ")
            ], tags=(str(d['id']),))
            
        # Ajout du total en bas du tableau
        if dimes_filtrees:
            self.tree.insert("", "end", values=["", "", "", "", ""], tags=("espace",))
            self.tree.insert("", "end", values=[
                "TOTAL",
                "",
                "",
                "",
                f"{total:,.0f} XOF".replace(",", " ")
            ], tags=("total",))

    def charger_dime(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        tags = item["tags"]
        
        # Ignorer les lignes spéciales (total, espace)
        if not tags or tags[0] in ("total", "espace"):
            return
            
        dime_id = int(tags[0])
        self.selected_dime_id = dime_id
        self.btn_enregistrer.configure(text="✏️ Modifier")
        
        dimes = self.controller.gestion.get_dimes()
        d = next((x for x in dimes if x['id'] == dime_id), None)
        
        if d:
            self.nom_var.set(d['nom'])
            self.prenom_var.set(d['prenom'])
            self.annee_var.set(str(d.get('annee', self.current_year)))
            self.mois_var.set(d['mois'])
            self.semaine_var.set(str(d['semaine']) if d['semaine'] != 0 else "")
            self.montant_var.set(str(int(d['montant_xof'])))
            
            # Afficher le bouton Ajouter (copie)
            self.btn_dupliquer.pack(side="left", padx=5)
            
    def supprimer_dime_handler(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showerror("Erreur", "Veuillez sélectionner une ligne")
            return
            
        item = self.tree.item(selection[0])
        tags = item["tags"]
        
        if not tags or tags[0] in ("total", "espace"):
            return

        if messagebox.askyesno("Confirmation", "Supprimer cette dîme ?"):
            dime_id = int(tags[0])
            if self.controller.gestion.supprimer_dime(dime_id):
                messagebox.showinfo("Succès", "Supprimé avec succès")
                self.actualiser_liste_dimes()
                self._reset_form()
            else:
                messagebox.showerror("Erreur", "Erreur lors de la suppression")
