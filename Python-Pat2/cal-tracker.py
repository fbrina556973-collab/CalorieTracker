import customtkinter as ctk
from tkinter import messagebox, ttk
from PIL import Image, ImageFilter, ImageEnhance
import sqlite3
import hashlib
from datetime import date
import os
import re

# ================= CONFIG =================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class CalorieTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Calorie Tracker - Fitness Edition")
        self.geometry("950x900")  # Increased height for Burner UI
        self.resizable(True, True)

        # App State
        self.current_user_id = None
        self.current_client_id = None
        
        # UI Colors
        self.COLOR_CARD_GOAL = "#4CAF50"
        self.COLOR_CARD_CONS = "#2196F3"
        self.COLOR_CARD_REM = "#FF9800"
        self.COLOR_CARD_OVER = "#FF5252" # Red for surplus
        self.COLOR_BTN_LOGOUT = "#f44336"

        self.connect_db()

        # Main Container
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.place(relwidth=1, relheight=1)

        self.show_welcome()

    # ================= DATABASE & UTILS =================
    def connect_db(self):
        conn = sqlite3.connect("calorie_tracker.db")
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            username TEXT UNIQUE, email TEXT UNIQUE, password TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS clients (
            client_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, 
            fullname TEXT, age INTEGER, weight REAL, height REAL, 
            gender TEXT, activity_level TEXT, calculated_daily_calories REAL)""")
        cur.execute("CREATE TABLE IF NOT EXISTS foodlist (food_id INTEGER PRIMARY KEY AUTOINCREMENT, foodname TEXT, calories_per_unit INTEGER)")
        cur.execute("""CREATE TABLE IF NOT EXISTS calorie_intake (
            calorie_intake_id INTEGER PRIMARY KEY AUTOINCREMENT, 
            client_id INTEGER, food_id INTEGER, quantity REAL, 
            intake_date DATE, calculated_calories REAL)""")
        
        cur.execute("SELECT COUNT(*) FROM foodlist")
        if cur.fetchone()[0] == 0:
            foods = [("Fried Chicken", 246), ("Apple", 52), ("Banana", 89), ("Rice", 130), ("Chicken Breast", 165), ("Egg", 155)]
            cur.executemany("INSERT INTO foodlist (foodname, calories_per_unit) VALUES (?,?)", foods)
        conn.commit()
        conn.close()

    def hash_password(self, p):
        return hashlib.sha256(p.encode()).hexdigest()

    def validate_password(self, p):
        if len(p) < 8: return False, "Min 8 characters required."
        if not re.search(r"[A-Z]", p): return False, "Need one uppercase letter."
        if not re.search(r"\d", p): return False, "Need at least one number."
        if not re.search(r"[!@#$%^&*()]", p): return False, "Need one special character."
        return True, ""

    def clear_screen(self):
        for widget in self.container.winfo_children(): widget.destroy()

    # ================= SCREENS =================
    def show_welcome(self):
        self.clear_screen()
        card = ctk.CTkFrame(self.container, width=450, height=350, corner_radius=25)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="💪", font=("Arial", 70)).pack(pady=(40, 10))
        ctk.CTkLabel(card, text="Calorie Tracker", font=("Arial", 32, "bold")).pack(pady=10)
        ctk.CTkButton(card, text="Get Started", command=self.show_login, height=45, width=220).pack(pady=20)

    def show_login(self):
        self.clear_screen()
        card = ctk.CTkFrame(self.container, width=400, height=520, corner_radius=25)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Login", font=("Arial", 28, "bold")).pack(pady=30)
        u_e = ctk.CTkEntry(card, placeholder_text="Username", width=300, height=45)
        p_e = ctk.CTkEntry(card, placeholder_text="Password", show="*", width=300, height=45)
        u_e.pack(pady=10); p_e.pack(pady=10)
        
        show_v = ctk.BooleanVar()
        ctk.CTkCheckBox(card, text="Show Password", variable=show_v, command=lambda: p_e.configure(show="" if show_v.get() else "*")).pack()
        
        def do_login():
            conn = sqlite3.connect("calorie_tracker.db")
            cur = conn.cursor()
            cur.execute("SELECT user_id FROM users WHERE username=? AND password=?", (u_e.get(), self.hash_password(p_e.get())))
            user = cur.fetchone()
            if not user:
                messagebox.showerror("Error", "Invalid credentials.")
                conn.close()
                return
            current_user_id = user[0]
            cur.execute("SELECT client_id FROM clients WHERE user_id=?", (current_user_id,))
            client = cur.fetchone()
            conn.close()
            if client:
                current_client_id = client[0]
                self.show_dashboard()
            else:
                self.show_profile_setup()
        ctk.CTkButton(card, text="Login", command=do_login, width=300, height=45).pack(pady=20)
        ctk.CTkButton(card, text="Forgot Password?", fg_color="transparent", text_color="gray", command=self.show_forgot_password).pack()
        ctk.CTkButton(card, text="Create Account", fg_color="transparent", command=self.show_register).pack()

    def show_register(self):
        self.clear_screen()
        card = ctk.CTkFrame(self.container, width=400, height=580, corner_radius=25)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Register", font=("Arial", 28, "bold")).pack(pady=20)
        ru_e = ctk.CTkEntry(card, placeholder_text="Username", width=300); ru_e.pack(pady=8)
        re_e = ctk.CTkEntry(card, placeholder_text="Email", width=300); re_e.pack(pady=8)
        rp_e = ctk.CTkEntry(card, placeholder_text="Password", show="*", width=300); rp_e.pack(pady=8)
        
        def do_reg():
            v, m = self.validate_password(rp_e.get())
            if not v: messagebox.showerror("Security", m); return
            try:
                conn = sqlite3.connect("calorie_tracker.db")
                cur = conn.cursor()
                cur.execute("INSERT INTO users (username, email, password) VALUES (?,?,?)", (ru_e.get(), re_e.get(), self.hash_password(rp_e.get())))
                conn.commit(); conn.close()
                messagebox.showinfo("Success", "Account Created!"); self.show_login()
            except: messagebox.showerror("Error", "Username or Email taken.")
        ctk.CTkButton(card, text="Register", command=do_reg, width=300).pack(pady=20)
        ctk.CTkButton(card, text="Back", fg_color="transparent", command=self.show_login).pack()

    def show_forgot_password(self):
        self.clear_screen()
        card = ctk.CTkFrame(self.container, width=400, height=450, corner_radius=25)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Reset Password", font=("Arial", 24, "bold")).pack(pady=20)
        fe = ctk.CTkEntry(card, placeholder_text="Enter Email", width=300); fe.pack(pady=10)
        fp = ctk.CTkEntry(card, placeholder_text="New Password", show="*", width=300); fp.pack(pady=10)
        
        def do_reset():
            v, m = self.validate_password(fp.get())
            if not v: messagebox.showerror("Error", m); return
            conn = sqlite3.connect("calorie_tracker.db"); cur = conn.cursor()
            cur.execute("UPDATE users SET password=? WHERE email=?", (self.hash_password(fp.get()), fe.get()))
            if cur.rowcount > 0: conn.commit(); messagebox.showinfo("Done", "Updated!"); self.show_login()
            else: messagebox.showerror("Error", "Email not found.")
            conn.close()
        ctk.CTkButton(card, text="Reset", command=do_reset, width=300).pack(pady=20)
        ctk.CTkButton(card, text="Back", fg_color="transparent", command=self.show_login).pack()

    def show_profile_setup(self):
        self.clear_screen()
        card = ctk.CTkFrame(self.container, width=450, height=550, corner_radius=25)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Profile Setup", font=("Arial", 24, "bold")).pack(pady=20)
        en = ctk.CTkEntry(card, placeholder_text="Full Name", width=320); en.pack(pady=8)
        ea = ctk.CTkEntry(card, placeholder_text="Age", width=320); ea.pack(pady=8)
        ew = ctk.CTkEntry(card, placeholder_text="Weight (kg)", width=320); ew.pack(pady=8)
        eh = ctk.CTkEntry(card, placeholder_text="Height (cm)", width=320); eh.pack(pady=8)
        vg = ctk.StringVar(value="Male"); va = ctk.StringVar(value="Sedentary")
        ctk.CTkOptionMenu(card, values=["Male","Female"], variable=vg, width=320).pack(pady=8)
        ctk.CTkOptionMenu(card, values=["Sedentary","Lightly Active","Moderately Active","Very Active"], variable=va, width=320).pack(pady=8)
        
        def save():
            try:
                w, h, a = float(ew.get()), float(eh.get()), int(ea.get())
                bmr = 10*w + 6.25*h - 5*a + (5 if vg.get()=="Male" else -161)
                daily = round(bmr * 1.2, 2)
                conn = sqlite3.connect("calorie_tracker.db"); cur = conn.cursor()
                cur.execute("INSERT INTO clients VALUES (NULL,?,?,?,?,?,?,?,?)", (self.current_user_id, en.get(), a, w, h, vg.get(), va.get(), daily))
                self.current_client_id = cur.lastrowid
                conn.commit(); conn.close(); self.show_dashboard()
            except: messagebox.showerror("Error", "Invalid Data")
        ctk.CTkButton(card, text="Complete", command=save, width=320).pack(pady=20)

    # ================= DASHBOARD & BURNER LOGIC =================
    def show_dashboard(self):
        self.clear_screen()
        conn = sqlite3.connect("calorie_tracker.db"); cur = conn.cursor()
        cur.execute("SELECT fullname, calculated_daily_calories FROM clients WHERE client_id=?", (self.current_client_id,))
        name, goal = cur.fetchone()
        cur.execute("SELECT SUM(calculated_calories) FROM calorie_intake WHERE client_id=? AND intake_date=?", (self.current_client_id, date.today()))
        consumed = cur.fetchone()[0] or 0.0
        cur.execute("SELECT f.foodname, ci.quantity, ci.calculated_calories FROM calorie_intake ci JOIN foodlist f ON ci.food_id=f.food_id WHERE ci.client_id=? AND ci.intake_date=?", (self.current_client_id, date.today()))
        history = cur.fetchall()
        cur.execute("SELECT foodname, calories_per_unit FROM foodlist"); foods = [f"{r[0]} ({r[1]} cal/100g)" for r in cur.fetchall()]
        conn.close()

        # Check for Surplus
        is_over = consumed > goal
        excess = consumed - goal if is_over else 0
        prog = min(consumed/goal, 1.0) if goal > 0 else 0

        # Header
        h_f = ctk.CTkFrame(self.container, fg_color="transparent")
        h_f.pack(fill="x", pady=20, padx=40)
        ctk.CTkLabel(h_f, text=f"Hello, {name}", font=("Arial", 26, "bold")).pack(side="left")
        ctk.CTkButton(h_f, text="Logout", fg_color=self.COLOR_BTN_LOGOUT, command=self.show_welcome, width=80).pack(side="right")

        # Stats Cards
        s_f = ctk.CTkFrame(self.container, fg_color="transparent")
        s_f.pack(pady=10)
        cards = [("Goal", goal, self.COLOR_CARD_GOAL), ("Consumed", consumed, self.COLOR_CARD_CONS), 
                 ("Remaining" if not is_over else "Surplus!", excess if is_over else goal-consumed, self.COLOR_CARD_REM if not is_over else self.COLOR_CARD_OVER)]
        for t, v, c in cards:
            card = ctk.CTkFrame(s_f, width=170, height=100, fg_color=c, corner_radius=15)
            card.pack(side="left", padx=15); card.pack_propagate(False)
            ctk.CTkLabel(card, text=t, text_color="white").pack(pady=(15,0))
            ctk.CTkLabel(card, text=f"{int(v)} cal", font=("Arial", 20, "bold"), text_color="white").pack()

        ctk.CTkProgressBar(self.container, width=600, height=12, progress_color=self.COLOR_CARD_OVER if is_over else "#4CAF50").pack(pady=20)
        self.container.winfo_children()[-1].set(prog)

        # --- CALORIE BURNER TASK ---
        if is_over:
            burn_f = ctk.CTkFrame(self.container, fg_color="#3d2b2b", border_color=self.COLOR_CARD_OVER, border_width=2, corner_radius=15)
            burn_f.pack(fill="x", padx=40, pady=10)
            
            # Exercise Formulas (approx calories burned per minute)
            run_m = int(excess / 11)   # Running (~11 cal/min)
            cycle_m = int(excess / 8) # Cycling (~8 cal/min)
            walk_m = int(excess / 4)  # Walking (~4 cal/min)
            
            ctk.CTkLabel(burn_f, text=f"🔥 CALORIE BURNER TASK: You are {int(excess)} cal over limit!", font=("Arial", 14, "bold"), text_color=self.COLOR_CARD_OVER).pack(pady=5)
            tasks = f"🏃 Run: {run_m} min  |  🚴 Cycle: {cycle_m} min  |  🚶 Walk: {walk_m} min"
            ctk.CTkLabel(burn_f, text=tasks, font=("Arial", 13)).pack(pady=(0, 10))

        # Main Area
        m_a = ctk.CTkFrame(self.container, fg_color="transparent"); m_a.pack(fill="both", expand=True, padx=40, pady=10)
        left = ctk.CTkFrame(m_a, width=300, fg_color="#2b2b2b", corner_radius=15); left.pack(side="left", fill="y", padx=(0,10))
        
        fv = ctk.StringVar(value=foods[0]); qv = ctk.StringVar(value="100")
        ctk.CTkOptionMenu(left, values=foods, variable=fv, width=220).pack(pady=20)
        ctk.CTkEntry(left, placeholder_text="Weight (g)", textvariable=qv, width=220).pack()
        
        def add():
            try:
                qty = float(qv.get()) / 100 # per 100g unit
                fname = fv.get().split(" (")[0]
                conn = sqlite3.connect("calorie_tracker.db"); cur = conn.cursor()
                cur.execute("SELECT food_id, calories_per_unit FROM foodlist WHERE foodname=?", (fname,))
                fid, cal = cur.fetchone()
                cur.execute("INSERT INTO calorie_intake (client_id, food_id, quantity, intake_date, calculated_calories) VALUES (?,?,?,?,?)",
                            (self.current_client_id, fid, float(qv.get()), date.today(), qty*cal))
                conn.commit(); conn.close(); self.show_dashboard()
            except: pass
        ctk.CTkButton(left, text="Log Food", command=add, fg_color="#4CAF50", width=220).pack(pady=20)

        right = ctk.CTkFrame(m_a, fg_color="#2b2b2b", corner_radius=15); right.pack(side="left", fill="both", expand=True)
        cols = ("Food", "Weight", "Calories")
        tree = ttk.Treeview(right, columns=cols, show="headings", height=8)
        for c in cols: tree.heading(c, text=c); tree.column(c, anchor="center")
        for r in history: tree.insert("", "end", values=(r[0], f"{int(r[1])}g", f"{int(r[2])} cal"))
        tree.pack(fill="both", expand=True, padx=10, pady=10)

if __name__ == "__main__":
    app = CalorieTrackerApp()
    app.mainloop()