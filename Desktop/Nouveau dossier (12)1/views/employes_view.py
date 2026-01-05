import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from config import COLORS, EMPLOYES_FONCTIONS, EMPLOYES_STATUTS
from views.components.date_entry import DateEntry

class EmployesView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="white")
        self.controller = controller
        self.selected_employe_id = None
        
        # Titre
        titre = ctk.CTkLabel(self, text="Gestion des Employés",
                             text_color=COLORS["texte"], font=("Arial", 28, "bold"))
        titre.pack(pady=20)
        
        main_content = ctk.CTkFrame(self, fg_color="white")
        main_content.pack(fill="both", expand=True, padx=20, pady=10)

        form_frame = ctk.CTkFrame(main_content, fg_color=COLORS["fond"], width=400)
        form_frame.pack(side="left", fill="y", padx=(0, 10))
        form_frame.pack_propagate(False)
        
        list_frame = ctk.CTkFrame(main_content, fg_color="white")
        list_frame.pack(side="right", fill="both", expand=True)

        self.creer_formulaire_employes(form_frame)
        self.creer_liste_employes(list_frame)

    def creer_formulaire_employes(self, parent):
        # Scrollable frame pour le formulaire si l'écran est petit
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(scroll_frame, text="Nouvel Employé", text_color=COLORS["texte"],
                     font=("Arial", 20, "bold")).pack(pady=(0, 20))

        # Nom
        ctk.CTkLabel(scroll_frame, text="Nom:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.employe_nom_var = ctk.StringVar()
        ctk.CTkEntry(scroll_frame, textvariable=self.employe_nom_var, placeholder_text="Nom", width=300).pack(fill="x", pady=(0, 10))

        # Prénom
        ctk.CTkLabel(scroll_frame, text="Prénom:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.employe_prenom_var = ctk.StringVar()
        ctk.CTkEntry(scroll_frame, textvariable=self.employe_prenom_var, placeholder_text="Prénom", width=300).pack(fill="x", pady=(0, 10))

        # Fonction
        ctk.CTkLabel(scroll_frame, text="Fonction:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.employe_fonction_var = ctk.StringVar(value="Secrétaire")
        ctk.CTkComboBox(scroll_frame, values=EMPLOYES_FONCTIONS, variable=self.employe_fonction_var, width=300).pack(fill="x", pady=(0, 10))

        # Date Naissance
        ctk.CTkLabel(scroll_frame, text="Date de Naissance:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.date_naissance_var = ctk.StringVar()
        DateEntry(scroll_frame, variable=self.date_naissance_var, width=300).pack(fill="x", pady=(0, 10))

        # Statut
        ctk.CTkLabel(scroll_frame, text="Statut:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.employe_statut_var = ctk.StringVar(value="Célibataire")
        ctk.CTkComboBox(scroll_frame, values=EMPLOYES_STATUTS, variable=self.employe_statut_var, width=300).pack(fill="x", pady=(0, 10))

        # Enfants
        ctk.CTkLabel(scroll_frame, text="Nombre d'enfants:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.employe_enfants_var = ctk.StringVar(value="0")
        ctk.CTkEntry(scroll_frame, textvariable=self.employe_enfants_var, width=300, placeholder_text="Ex: 0, 1, 2...").pack(fill="x", pady=(0, 10))

        # Date Embauche
        # Date Embauche
        ctk.CTkLabel(scroll_frame, text="Date d'Embauche:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.date_embauche_var = ctk.StringVar()
        DateEntry(scroll_frame, variable=self.date_embauche_var, width=300).pack(fill="x", pady=(0, 10))

        # Date Débauche
        ctk.CTkLabel(scroll_frame, text="Date de Débauche:", text_color=COLORS["texte"], font=("Arial", 12)).pack(anchor="w", pady=(5, 2))
        self.date_debauche_var = ctk.StringVar()
        DateEntry(scroll_frame, variable=self.date_debauche_var, width=300).pack(fill="x", pady=(0, 20))

        # Boutons d'action
        btns_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        btns_frame.pack(fill="x", pady=10)
        
        self.btn_enregistrer = ctk.CTkButton(btns_frame, text="💾 Enregistrer", command=self.sauvegarder_employe_handler,
                                    fg_color=COLORS["principale"], hover_color="#3A80D2", font=("Arial", 14, "bold"), height=40)
        self.btn_enregistrer.pack(side="left", fill="x", expand=True, padx=(0, 5))

        ctk.CTkButton(btns_frame, text="✨ Nouveau", command=self._reset_form,
                      fg_color=COLORS["secondaire"], hover_color="#5DADE2", font=("Arial", 12), width=80).pack(side="right")

    def _valider_date(self, j, m, a):
        try:
            d = f"{a.strip()}-{m.strip().zfill(2)}-{j.strip().zfill(2)}"
            datetime.strptime(d, "%Y-%m-%d")
            return d
        except ValueError:
            return None

    def sauvegarder_employe_handler(self):
        nom = self.employe_nom_var.get().strip()
        prenom = self.employe_prenom_var.get().strip()
        
        if not nom or not prenom:
            messagebox.showerror("Erreur", "Veuillez remplir le nom et le prénom")
            return

        # Validation Dates
        date_naiss = self.date_naissance_var.get().strip()
        if not date_naiss:
            messagebox.showerror("Erreur", "Veuillez saisir la date de naissance")
            return
        try:
            datetime.strptime(date_naiss, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Erreur", "Date de naissance invalide (format AAAA-MM-JJ)")
            return

        date_emb = self.date_embauche_var.get().strip()
        if not date_emb:
            messagebox.showerror("Erreur", "Veuillez saisir la date d'embauche")
            return
        try:
            datetime.strptime(date_emb, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Erreur", "Date d'embauche invalide (format AAAA-MM-JJ)")
            return

        # Date Débauche (optionnelle)
        date_deb = self.date_debauche_var.get().strip()
        if date_deb:
            try:
                datetime.strptime(date_deb, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Erreur", "Date de débauche invalide (format AAAA-MM-JJ)")
                return
        else:
            date_deb = None

        try:
            enfants = int(self.employe_enfants_var.get().strip())
        except ValueError:
            messagebox.showerror("Erreur", "Le nombre d'enfants doit être un nombre entier")
            return

        if self.selected_employe_id:
            # Modification
            ok = self.controller.gestion.modifier_employe(
                self.selected_employe_id,
                nom, prenom, self.employe_fonction_var.get(),
                date_naissance=date_naiss,
                date_embauche=date_emb,
                date_debauche=date_deb,
                statut=self.employe_statut_var.get(),
                nombre_enfants=enfants
            )
            msg_succes = "Employé modifié avec succès!"
        else:
            # Ajout
            ok = self.controller.gestion.ajouter_employe(
                nom, prenom, self.employe_fonction_var.get(),
                date_naissance=date_naiss,
                date_embauche=date_emb,
                statut=self.employe_statut_var.get(),
                nombre_enfants=enfants
            )
            msg_succes = "Employé ajouté avec succès!"
        
        if ok:
            messagebox.showinfo("Succès", msg_succes)
            self._reset_form()
            self.actualiser_liste_employes()
        else:
            messagebox.showerror("Erreur", "Erreur lors de l'enregistrement")

    def _reset_form(self):
        self.selected_employe_id = None
        self.btn_enregistrer.configure(text="👥 Ajouter l'Employé")
        
        self.employe_nom_var.set("")
        self.employe_prenom_var.set("")
        self.employe_enfants_var.set("0")
        self.employe_statut_var.set("Célibataire")
        self.employe_fonction_var.set("Secrétaire")
        
        self.date_naissance_var.set("")
        self.date_embauche_var.set("")
        self.date_debauche_var.set("")

    def charger_employe(self, event):
        selection = self.employes_tree.selection()
        if not selection:
            return
            
        item = self.employes_tree.item(selection[0])
        employe_id = int(item["tags"][0])
        self.selected_employe_id = employe_id
        self.btn_enregistrer.configure(text="✏️ Modifier l'Employé")
        
        # Récupérer les données complètes depuis la liste affichée ou la DB
        # Ici on utilise les valeurs du tableau, mais pour les dates brutes c'est mieux de parser
        vals = item["values"]
        # vals = [Nom Prenom, Fonction, Naissance, Statut, Enfants, Embauche, Debauche]
        
        # Découpage Nom/Prénom (approximatif si composé, idéalement fetch DB)
        # On va fetcher depuis la DB pour être sûr
        employes = self.controller.gestion.get_employes()
        emp = next((e for e in employes if e['id'] == employe_id), None)
        
        if emp:
            self.employe_nom_var.set(emp['nom'])
            self.employe_prenom_var.set(emp['prenom'])
            self.employe_fonction_var.set(emp['fonction'])
            self.employe_statut_var.set(emp.get('statut') or "Célibataire")
            self.employe_enfants_var.set(str(emp.get('nombre_enfants') or 0))
            
            # Charger les dates directement au format YYYY-MM-DD
            self.date_naissance_var.set(emp.get('date_naissance') or "")
            self.date_embauche_var.set(emp.get('date_embauche') or "")
            self.date_debauche_var.set(emp.get('date_debauche') or "")

    def creer_liste_employes(self, parent):
        ctk.CTkLabel(parent, text="Liste des Employés", text_color=COLORS["texte"],
                     font=("Arial", 20, "bold")).pack(pady=10)
        
        # Filtres
        # Filtres (Scrollable Single Line)
        filtre_scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent", height=60, orientation="horizontal")
        filtre_scroll.pack(fill="x", padx=10, pady=10)
        
        filtre_frame = ctk.CTkFrame(filtre_scroll, fg_color=COLORS["fond"])
        filtre_frame.pack(fill="x", expand=True)

        ctk.CTkLabel(filtre_frame, text="Rechercher:", text_color=COLORS["texte"]).pack(side="left", padx=5)
        self.recherche_nom_var = ctk.StringVar()
        ctk.CTkEntry(filtre_frame, textvariable=self.recherche_nom_var, placeholder_text="Nom ou Prénom...", width=200).pack(side="left", padx=5)
        
        ctk.CTkLabel(filtre_frame, text="Fonction:", text_color=COLORS["texte"]).pack(side="left", padx=5)
        self.filtre_fonction_var = ctk.StringVar(value="Toutes")
        ctk.CTkComboBox(filtre_frame, values=["Toutes"] + EMPLOYES_FONCTIONS, variable=self.filtre_fonction_var, width=150).pack(side="left", padx=5)
        
        ctk.CTkButton(filtre_frame, text="🔍 Filtrer", command=self.actualiser_liste_employes,
                      fg_color=COLORS["principale"], width=100).pack(side="left", padx=10)

        # Tableau
        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        colonnes = ["Nom & Prénom", "Fonction", "Naissance", "Statut", "Enfants", "Embauche", "Débauche"]
        self.employes_tree = ttk.Treeview(table_frame, columns=colonnes, show="headings", height=15)
        
        largeurs = [200, 150, 100, 100, 60, 100, 100]
        for i, col in enumerate(colonnes):
            self.employes_tree.heading(col, text=col)
            self.employes_tree.column(col, width=largeurs[i])

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.employes_tree.yview)
        self.employes_tree.configure(yscrollcommand=scrollbar.set)
        self.employes_tree.bind("<<TreeviewSelect>>", self.charger_employe)

        btn_frame = ctk.CTkFrame(table_frame, fg_color="white")
        btn_frame.pack(side="bottom", fill="x", pady=5)
        btn_supprimer = ctk.CTkButton(btn_frame, text="🗑️ Supprimer l'employé sélectionné",
                                      command=self.supprimer_employe_handler, fg_color=COLORS["alerte"],
                                      hover_color="#C0392B", font=("Arial", 12))
        btn_supprimer.pack(side="left", padx=10)

        self.employes_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.actualiser_liste_employes()
        
    def actualiser_liste_employes(self):
        for item in self.employes_tree.get_children():
            self.employes_tree.delete(item)
            
        employes = self.controller.gestion.get_employes()
        
        recherche = self.recherche_nom_var.get().lower().strip()
        filtre_fonc = self.filtre_fonction_var.get()
        
        for emp in employes:
            nom_complet = f"{emp['nom']} {emp['prenom']}".lower()
            
            match_nom = recherche in nom_complet
            match_fonc = (filtre_fonc == "Toutes" or emp['fonction'] == filtre_fonc)
            
            if match_nom and match_fonc:
                self.employes_tree.insert("", "end", values=[
                    f"{emp['nom']} {emp['prenom']}",
                    emp['fonction'],
                    emp.get('date_naissance') or "",
                    emp.get('statut') or "",
                    emp.get('nombre_enfants') or 0,
                    emp.get('date_embauche') or "",
                    emp.get('date_debauche') or ""
                ], tags=(str(emp['id']),)) # Stocker l'ID dans les tags pour la suppression

    def supprimer_employe_handler(self):
        selection = self.employes_tree.selection()
        if not selection:
            messagebox.showerror("Erreur", "Veuillez sélectionner un employé à supprimer")
            return
        
        item = self.employes_tree.item(selection[0])
        employe_id = int(item["tags"][0]) # Récupération de l'ID depuis les tags
        nom_complet = item["values"][0]
        
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer {nom_complet} ?"):
            if self.controller.gestion.supprimer_employe(employe_id):
                messagebox.showinfo("Succès", "Employé supprimé avec succès!")
                self.actualiser_liste_employes()
            else:
                messagebox.showerror("Erreur", "Erreur lors de la suppression de l’employé")
