import customtkinter as ctk
from datetime import datetime, timedelta
import calendar
from config import COLORS

class DateEntry(ctk.CTkFrame):
    def __init__(self, parent, width=140, height=30, placeholder_text="AAAA-MM-JJ", variable=None, **kwargs):
        super().__init__(parent, width=width, height=height, fg_color="transparent", **kwargs)
        
        self.variable = variable
        self.placeholder_text = placeholder_text
        self.popup = None
        
        # Frame container poour coller l'entrée et le bouton
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        
        # Champs de texte (Entry)
        self.entry = ctk.CTkEntry(self.container, 
                                  placeholder_text=self.placeholder_text,
                                  width=width - 40, 
                                  height=height,
                                  font=("Arial", 12))
        self.entry.pack(side="left", fill="x", expand=True)
        
        if self.variable:
            self.entry.configure(textvariable=self.variable)
            
        # Bouton Calendrier
        self.btn_cal = ctk.CTkButton(self.container, text="📅", 
                                     width=35, 
                                     height=height,
                                     fg_color=COLORS["principale"],
                                     hover_color=COLORS["secondaire"],
                                     command=self.open_calendar)
        self.btn_cal.pack(side="right", padx=(5, 0))

    def get(self):
        return self.entry.get()
        
    def set(self, value):
        if self.variable:
            self.variable.set(value)
        else:
            self.entry.delete(0, "end")
            self.entry.insert(0, value)

    def open_calendar(self):
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.lift()
            return

        self.popup = CalendarPopup(self)
        # Positionner le popup sous le bouton
        try:
            x = self.btn_cal.winfo_rootx()
            y = self.btn_cal.winfo_rooty() + self.btn_cal.winfo_height() + 5
            self.popup.geometry(f"+{x-100}+{y}")
        except:
            pass

class CalendarPopup(ctk.CTkToplevel):
    def __init__(self, parent_widget):
        super().__init__()
        self.parent_widget = parent_widget
        self.title("Choisir une date")
        self.geometry("300x320")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        
        # Date actuelle par défaut ou celle du champ
        try:
            current_date_str = self.parent_widget.get()
            self.current_date = datetime.strptime(current_date_str, "%Y-%m-%d")
        except:
            self.current_date = datetime.now()
            
        self.display_year = self.current_date.year
        self.display_month = self.current_date.month
        
        self.setup_ui()
        self.update_calendar()
        
        # Fermer si on clique ailleurs (focus out)
        # self.bind("<FocusOut>", lambda e: self.destroy()) 

    def setup_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(header_frame, text="<<", width=30, command=self.prev_month,
                     fg_color="transparent", text_color=COLORS["texte"], hover_color=COLORS["ternaire"]).pack(side="left")
                     
        self.lbl_month = ctk.CTkLabel(header_frame, text="", font=("Arial", 14, "bold"), text_color=COLORS["texte"])
        self.lbl_month.pack(side="left", expand=True)
        
        ctk.CTkButton(header_frame, text=">>", width=30, command=self.next_month,
                     fg_color="transparent", text_color=COLORS["texte"], hover_color=COLORS["ternaire"]).pack(side="right")
        
        # Jours de la semaine
        days_frame = ctk.CTkFrame(self, fg_color="transparent")
        days_frame.pack(fill="x", padx=10)
        days = ["Lu", "Ma", "Me", "Je", "Ve", "Sa", "Di"]
        for col, day in enumerate(days):
            lbl = ctk.CTkLabel(days_frame, text=day, font=("Arial", 10, "bold"), width=35, text_color=COLORS["texte"])
            lbl.grid(row=0, column=col, sticky="ew")
            
        days_frame.columnconfigure((0,1,2,3,4,5,6), weight=1)

        # Grille des jours
        self.calendar_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.calendar_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.calendar_frame.columnconfigure((0,1,2,3,4,5,6), weight=1)

    def update_calendar(self):
        # Nettoyer
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
            
        # Titre mois
        month_name = CalendarPopup.get_month_name(self.display_month)
        self.lbl_month.configure(text=f"{month_name} {self.display_year}")
        
        # Calcul des jours
        month_range = calendar.monthrange(self.display_year, self.display_month)
        first_day_weekday = month_range[0] # 0 = Lundi, 6 = Dimanche
        num_days = month_range[1]
        
        row = 0
        col = first_day_weekday
        
        today = datetime.now()
        
        for day in range(1, num_days + 1):
            is_today = (day == today.day and self.display_month == today.month and self.display_year == today.year)
            is_selected = (day == self.current_date.day and self.display_month == self.current_date.month and self.display_year == self.current_date.year)
            
            fg_color = "transparent"
            text_color = COLORS["texte"]
            hover_color = COLORS["ternaire"]
            
            if is_selected:
                fg_color = COLORS["principale"]
                text_color = "white"
                hover_color = COLORS["principale"]
            elif is_today:
                fg_color = COLORS["secondaire"]
                text_color = "white"
            
            btn = ctk.CTkButton(self.calendar_frame, text=str(day), width=35, height=30,
                                fg_color=fg_color, text_color=text_color, hover_color=hover_color,
                                font=("Arial", 11),
                                command=lambda d=day: self.select_date(d))
            btn.grid(row=row, column=col, padx=2, pady=2)
            
            col += 1
            if col > 6:
                col = 0
                row += 1

    def prev_month(self):
        self.display_month -= 1
        if self.display_month < 1:
            self.display_month = 12
            self.display_year -= 1
        self.update_calendar()

    def next_month(self):
        self.display_month += 1
        if self.display_month > 12:
            self.display_month = 1
            self.display_year += 1
        self.update_calendar()

    def select_date(self, day):
        selected_date = datetime(self.display_year, self.display_month, day)
        date_str = selected_date.strftime("%Y-%m-%d")
        self.parent_widget.set(date_str)
        self.destroy()

    @staticmethod
    def get_month_name(month_num):
        months = ["", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin", 
                  "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
        return months[month_num]
