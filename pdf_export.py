"""
Export PDF – SANS .ttf – caractères Latin-1 uniquement
Tiret long remplacé par tiret simple, accents supprimés
"""
from fpdf import FPDF
from datetime import datetime
from typing import List, Dict
import os
import sys

# ========== GESTION DES CHEMINS POUR EXPORTS ========== #
def get_export_dir():
    """
    Retourne le dossier pour les exports PDF avec permissions d'écriture
    Priorité : Documents > Bureau > AppData
    """
    try:
        # 1. Dossier Documents (standard Windows, toujours accessible)
        documents_dir = os.path.join(os.path.expanduser("~"), "Documents", "EFinance_Exports")
        os.makedirs(documents_dir, exist_ok=True)
        # Tester l'écriture
        test_file = os.path.join(documents_dir, "test_write.tmp")
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        return documents_dir
    except Exception:
        pass
    
    try:
        # 2. Bureau (facile d'accès)
        desktop_dir = os.path.join(os.path.expanduser("~"), "Desktop", "EFinance_Exports")
        os.makedirs(desktop_dir, exist_ok=True)
        return desktop_dir
    except Exception:
        pass
    
    try:
        # 3. AppData Local (toujours accessible)
        appdata_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "EFinance", "Exports")
        os.makedirs(appdata_dir, exist_ok=True)
        return appdata_dir
    except Exception:
        pass
    
    # 4. Dernier recours : dossier temporaire
    import tempfile
    return tempfile.gettempdir()

def get_pdf_filepath(filename: str) -> str:
    """Retourne le chemin complet avec permissions d'écriture"""
    export_dir = get_export_dir()
    return os.path.join(export_dir, filename)

MM = 72 / 25.4   # 1 mm en points PDF

class PDFRapport(FPDF):
    def __init__(self, periode: str):
        super().__init__()
        self.periode = periode
        self.set_auto_page_break(auto=True, margin=15*MM)
        self.add_page()

    def header(self):
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, f"Rapport Finances Eglise - {self.periode}", ln=True, align="C")
        self.ln(6)

    def footer(self):
        self.set_y(-20*MM)
        self.set_font("Helvetica", "I", 9)
        self.cell(0, 8, f"Genere le {datetime.now():%d/%m/%Y a %H:%M}", ln=True, align="R")

    def titre_section(self, text: str, r=0, g=0, b=0):
        self.ln(4)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(r, g, b)
        self.cell(0, 8, text, ln=True)
        self.set_text_color(0, 0, 0)
        self.ln(2)

    def tableau(self, headers: List[str], rows: List[List[str]]):
        """Tableau qui tient sur une page A4 (210 mm)"""
        col_widths = [22, 45, 50, 55, 25]
        line_height = 6

        self.set_font("Helvetica", "", 9)
        # entête
        self.set_fill_color(220, 220, 220)
        for i, head in enumerate(headers):
            self.cell(col_widths[i], line_height, head, border=1, fill=True, align="C")
        self.ln()
        # corps
        for row in rows:
            for i, txt in enumerate(row):
                self.cell(col_widths[i], line_height, str(txt), border=1, align="L")
            self.ln()

    def tableau_budget(self, headers: List[str], rows: List[List[str]]):
        """Tableau spécial pour le budget avec largeurs personnalisées"""
        col_widths = [70, 90, 40]
        line_height = 7
        
        self.set_font("Helvetica", "", 9)
        # Entête
        self.set_fill_color(220, 220, 220)
        for i, head in enumerate(headers):
            self.cell(col_widths[i], line_height, head, border=1, fill=True, align="C")
        self.ln()
        # Corps
        for row in rows:
            for i, txt in enumerate(row):
                self.cell(col_widths[i], line_height, str(txt), border=1, align="L")
            self.ln()

# ========== FONCTIONS D'EXPORT ========== #
def ecrire_pdf(fichier: str, transactions: List[Dict], total_rev: float,
               total_dep: float, periode: str):
    """Generation du fichier PDF complet (revenus + dépenses)"""
    try:
        fichier_final = get_pdf_filepath(fichier)
        
        pdf = PDFRapport(periode)

        pdf.titre_section("Rapport Finances Eglise - " + periode, r=60, g=60, b=160)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, f"Total Revenus : {total_rev:,.2f} XOF", ln=True)
        pdf.cell(0, 7, f"Total Dépenses : {total_dep:,.2f} XOF", ln=True)
        solde = total_rev - total_dep
        pdf.set_text_color(0, 150, 0) if solde >= 0 else pdf.set_text_color(200, 0, 0)
        pdf.cell(0, 7, f"Solde : {solde:,.2f} XOF", ln=True)
        pdf.set_text_color(0, 0, 0)

        pdf.titre_section("Détail des transactions", r=60, g=60, b=160)
        headers = ["Date", "Type", "Catégorie/Bénéficiaire", "Description", "Montant"]
        
        rows = []
        for t in transactions:
            rows.append([
                t['date'],
                t['type'],
                t['sous_type'],
                (t['description'] or '').replace("–", "-")[:40],
                f"{t['montant']:,.0f}"
            ])
        pdf.tableau(headers, rows)

        pdf.output(fichier_final)
        return fichier_final
    except Exception as e:
        raise Exception(f"Erreur création PDF: {str(e)}")

def ecrire_pdf_revenus(fichier: str, transactions: List[Dict], total_rev: float, periode: str):
    """Generation du fichier PDF pour les revenus uniquement"""
    try:
        fichier_final = get_pdf_filepath(fichier)
        
        pdf = PDFRapport(periode)

        pdf.titre_section("Rapport Revenus Eglise AD Baguida", r=60, g=60, b=160)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, f"Total Revenus : {total_rev:,.2f} XOF", ln=True)
        pdf.set_text_color(0, 0, 0)

        pdf.titre_section("Détail des revenus", r=60, g=60, b=160)
        headers = ["Date", "Type", "Catégorie", "Description", "Montant"]
        
        rows = []
        for t in transactions:
            rows.append([
                t['date'],
                t['type'],
                t['sous_type'],
                (t['description'] or '').replace("–", "-")[:40],
                f"{t['montant']:,.0f}"
            ])
        
        if transactions:
            
            rows.append(["TOTAL", "", "", "", f"{total_rev:,.0f}"])
        
        pdf.tableau(headers, rows)
        pdf.output(fichier_final)
        return fichier_final
    except Exception as e:
        raise Exception(f"Erreur création PDF revenus: {str(e)}")
    
def ecrire_pdf_depenses(fichier: str, transactions: List[Dict], total_dep: float, periode: str):
    """Generation du fichier PDF pour les dépenses uniquement"""
    try:
        fichier_final = get_pdf_filepath(fichier)
        
        pdf = PDFRapport(periode)

        pdf.titre_section("Rapport Dépenses Eglise AD Baguida", r=60, g=60, b=160)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, f"Total Dépenses : {total_dep:,.2f} XOF", ln=True)
        pdf.set_text_color(0, 0, 0)

        pdf.titre_section("Détail des dépenses", r=60, g=60, b=160)
        headers = ["Date", "Type", "Bénéficiaire", "Description", "Montant"]
        
        rows = []
        for t in transactions:
            rows.append([
                t['date'],
                t['type'],
                t['sous_type'],
                (t['description'] or '').replace("–", "-")[:40],
                f"{t['montant']:,.0f}"
            ])
        
        if transactions:
            
            rows.append(["TOTAL", "", "", "", f"{total_dep:,.0f}"])
        
        pdf.tableau(headers, rows)
        pdf.output(fichier_final)
        return fichier_final
    except Exception as e:
        raise Exception(f"Erreur création PDF dépenses: {str(e)}")

def ecrire_pdf_budget(fichier: str, charges_data: List[Dict], produits_data: List[Dict], 
                     totaux: Dict, annee: int):
    """Génère un PDF pour le budget annuel"""
    try:
        fichier_final = get_pdf_filepath(fichier)
        
        pdf = PDFRapport(f"Budget {annee}")
        
        pdf.titre_section(f"Budget Annuel {annee} - Eglise AD Baguida", r=60, g=60, b=160)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, f"Total Charges : {totaux['total_charges']:,.2f} XOF", ln=True)
        pdf.cell(0, 7, f"Total Produits : {totaux['total_produits']:,.2f} XOF", ln=True)
        pdf.set_text_color(0, 150, 0)
        pdf.cell(0, 7, f"Total Budgétaire : {totaux['total_budget']:,.2f} XOF", ln=True)
        pdf.set_text_color(0, 0, 0)
        
        if charges_data:
            pdf.titre_section("CHARGES", r=200, g=0, b=0)
            
            headers_charges = ["Catégorie", "Description", "Montant"]
            rows_charges = []
            
            for charge in charges_data:
                rows_charges.append([
                    charge['categorie'],
                    (charge['description'] or '')[:40],
                    f"{charge['montant']:,.0f}"
                ])
            
            if charges_data:
                
                rows_charges.append(["TOTAL CHARGES", "", f"{totaux['total_charges']:,.0f}"])
            
            pdf.tableau_budget(headers_charges, rows_charges)
        
        pdf.ln(10)
        
        if produits_data:
            pdf.titre_section("PRODUITS", r=0, g=150, b=0)
            
            headers_produits = ["Catégorie", "Description", "Montant"]
            rows_produits = []
            
            for produit in produits_data:
                rows_produits.append([
                    produit['categorie'],
                    (produit['description'] or '')[:40],
                    f"{produit['montant']:,.0f}"
                ])
            
            if produits_data:
                
                rows_produits.append(["TOTAL PRODUITS", "", f"{totaux['total_produits']:,.0f}"])
            
            pdf.tableau_budget(headers_produits, rows_produits)
        
        pdf.ln(10)
        pdf.titre_section("RÉSUMÉ BUDGÉTAIRE", r=60, g=60, b=160)
        
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, f"Solde Budgétaire : {totaux['total_budget']:,.0f} XOF", ln=True)
        
        if totaux['total_produits'] > 0:
            ratio = (totaux['total_charges'] / totaux['total_produits']) * 100
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, f"Ratio Charges/Produits : {ratio:.1f}%", ln=True)
        
        pdf.output(fichier_final)
        return fichier_final
    except Exception as e:
        raise Exception(f"Erreur création PDF budget: {str(e)}")