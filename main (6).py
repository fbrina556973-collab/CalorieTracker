
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, font, simpledialog
from datetime import datetime

def main():
    con = sqlite3.connect('fitness_tracker.db')
    cur = con.cursor()
    
    
    cur.execute('PRAGMA foreign_keys = ON')
    
    # Database config for calorie tracker with foreign keys
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            fullname TEXT,
            location TEXT
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            calories_per_unit INTEGER NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS calories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            food_id INTEGER,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            calories INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE SET NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user_limits (
            user_id INTEGER PRIMARY KEY,
            daily_calorie_limit INTEGER NOT NULL DEFAULT 2000,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    con.commit()

    root = tk.Tk()
    root.title("Calorie Tracker")
    root.geometry("700x550")
    root.config(bg="white")
    
    # Set minimum window size and allow fullscreen
    root.minsize(600, 500)
    # Remove maximum size limit to allow fullscreen
    root.state('zoomed')  # Start maximized on Windows

    frame_home = tk.Frame(root, bg="#0b74ff")
    frame_login = tk.Frame(root, bg="white")
    frame_register = tk.Frame(root, bg="white")
    frame_tracker = tk.Frame(root, bg="white")

    def show_home():
        frame_login.pack_forget()
        frame_register.pack_forget()
        frame_tracker.pack_forget()
        frame_home.pack(fill="both", expand=True)

    def show_login():
        frame_home.pack_forget()
        frame_register.pack_forget()
        frame_tracker.pack_forget()
        frame_login.pack(fill="both", expand=True)

    def show_tracker():
        frame_home.pack_forget()
        frame_login.pack_forget()
        frame_register.pack_forget()
        frame_tracker.pack(fill="both", expand=True)
        update_calorie_list()

    # Responsive fonts
    title_font = font.Font(family="Arial", size=30, weight="bold")
    subtitle_font = font.Font(family="Arial", size=14)
    login_title_font = font.Font(family="Arial", size=24, weight="bold")
    login_label_font = font.Font(family="Arial", size=12)
    button_font = font.Font(family="Arial", size=16, weight="bold")
    entry_font = font.Font(family="Arial", size=14)

    def adjust_font_on_resize(event=None):
        width = root.winfo_width()
        # Add maximum limits to prevent fonts from getting too large
        new_title_font_size = max(20, min(50, int(width * 0.05)))
        new_subtitle_font_size = max(10, min(20, int(new_title_font_size * 0.6)))
        new_login_title_font_size = max(16, min(32, int(new_title_font_size * 0.8)))
        new_login_label_font_size = max(10, min(16, int(new_subtitle_font_size * 0.7)))
        new_button_font_size = max(11, min(20, int(new_login_label_font_size * 1.3)))
        new_entry_font_size = max(10, min(18, int(new_login_label_font_size * 1.2)))
        title_font.config(size=new_title_font_size)
        subtitle_font.config(size=new_subtitle_font_size)
        login_title_font.config(size=new_login_title_font_size)
        login_label_font.config(size=new_login_label_font_size)
        button_font.config(size=new_button_font_size)
        entry_font.config(size=new_entry_font_size)

    root.bind("<Configure>", adjust_font_on_resize)

    # Home frame
    title = tk.Label(frame_home, text="Nutrition tracking\nfor real life",
                     font=title_font, fg="white", bg="#0b74ff")
    title.pack(pady=70)

    subtitle = tk.Label(frame_home,
                        text="Track your food, calories, and progress.",
                        font=subtitle_font, fg="white", bg="#0b74ff")
    subtitle.pack()

    button_container = tk.Frame(frame_home, bg="#0b74ff")
    button_container.pack(pady=40)
    
    btn_login = tk.Button(button_container, text="LOGIN",
                          font=button_font,
                          bg="white", fg="#0b74ff",
                          padx=30, pady=10, command=show_login)
    btn_login.pack(side=tk.LEFT, padx=10)
    
    def show_register():
        frame_home.pack_forget()
        frame_tracker.pack_forget()
        frame_register.pack(fill="both", expand=True)
    
    btn_register = tk.Button(button_container, text="REGISTER",
                             font=button_font,
                             bg="white", fg="#0b74ff",
                             padx=30, pady=10, command=show_register)
    btn_register.pack(side=tk.LEFT, padx=10)

    # Login frame (simple login only)
    login_container = tk.Frame(frame_login, bg="white")
    login_container.pack(expand=True, fill="both", padx=20)

    tk.Label(login_container, text="Login",
             font=login_title_font, bg="white").pack(pady=30)

    tk.Label(login_container, text="Username:", bg="white",
             font=login_label_font).pack(pady=(15, 0))
    entry_login_username = tk.Entry(login_container, font=entry_font)
    entry_login_username.pack(pady=5, padx=20, fill="x")

    tk.Label(login_container, text="Password:", bg="white",
             font=login_label_font).pack(pady=(15, 0))
    entry_login_password = tk.Entry(login_container, font=entry_font, show="*")
    entry_login_password.pack(pady=5, padx=20, fill="x")

    def do_login():
        username = entry_login_username.get().strip()
        password = entry_login_password.get().strip()
        if not username or not password:
            messagebox.showerror("Error", "Please fill in all fields.")
            return
        try:
            cur.execute("SELECT id, fullname FROM users WHERE username=? AND password=?", (username, password))
            result = cur.fetchone()
            if result:
                messagebox.showinfo("Login Success", f"Welcome back, {result[1] or username}!")
                root.current_user_id = result[0]
                root.current_username = username
                root.current_fullname = result[1]
                show_tracker()
            else:
                messagebox.showerror("Login Failed", "Invalid username or password.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    btn_login_submit = tk.Button(login_container, text="Login",
                                 font=button_font, bg="#0b74ff", fg="white",
                                 padx=20, pady=10, command=do_login)
    btn_login_submit.pack(pady=20)
    
    btn_back_to_home = tk.Button(login_container, text="Back",
                                  font=login_label_font, bg="gray", fg="white",
                                  padx=20, pady=5, command=show_home)
    btn_back_to_home.pack(pady=5)

    entry_login_username.bind("<Return>", lambda event: do_login())
    entry_login_password.bind("<Return>", lambda event: do_login())

    # Register frame (separate registration)
    register_container = tk.Frame(frame_register, bg="white")
    register_container.pack(expand=True, fill="both", padx=20)

    tk.Label(register_container, text="Create Account",
             font=login_title_font, bg="white").pack(pady=30)

    tk.Label(register_container, text="Full Name:", bg="white",
             font=login_label_font).pack()
    entry_reg_name = tk.Entry(register_container, font=entry_font)
    entry_reg_name.pack(pady=5, padx=20, fill="x")

    tk.Label(register_container, text="Location:", bg="white",
             font=login_label_font).pack(pady=(15, 0))
    entry_reg_location = tk.Entry(register_container, font=entry_font)
    entry_reg_location.pack(pady=5, padx=20, fill="x")

    tk.Label(register_container, text="Username:", bg="white",
             font=login_label_font).pack(pady=(15, 0))
    entry_reg_username = tk.Entry(register_container, font=entry_font)
    entry_reg_username.pack(pady=5, padx=20, fill="x")

    tk.Label(register_container, text="Password:", bg="white",
             font=login_label_font).pack(pady=(15, 0))
    entry_reg_password = tk.Entry(register_container, font=entry_font, show="*")
    entry_reg_password.pack(pady=5, padx=20, fill="x")

    def do_register():
        username = entry_reg_username.get().strip()
        password = entry_reg_password.get().strip()
        fullname = entry_reg_name.get().strip()
        location = entry_reg_location.get().strip()
        if not username or not password or not fullname:
            messagebox.showerror("Error", "Please fill in all required fields.")
            return
        try:
            cur.execute("SELECT * FROM users WHERE username=?", (username,))
            if cur.fetchone():
                messagebox.showerror("Error", "Username already exists.")
                return
            cur.execute("INSERT INTO users (username, password, fullname, location) VALUES (?, ?, ?, ?)", (username, password, fullname, location))
            con.commit()
            user_id = cur.lastrowid
            messagebox.showinfo("Registration Success", f"Welcome, {fullname}!")
            root.current_user_id = user_id
            root.current_username = username
            root.current_fullname = fullname
            show_tracker()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    btn_register_submit = tk.Button(register_container, text="Register",
                                    font=button_font, bg="#0b74ff", fg="white",
                                    padx=20, pady=10, command=do_register)
    btn_register_submit.pack(pady=20)
    
    btn_back_to_home2 = tk.Button(register_container, text="Back",
                                   font=login_label_font, bg="gray", fg="white",
                                   padx=20, pady=5, command=show_home)
    btn_back_to_home2.pack(pady=5)

    entry_reg_name.bind("<Return>", lambda event: do_register())
    entry_reg_location.bind("<Return>", lambda event: do_register())
    entry_reg_username.bind("<Return>", lambda event: do_register())
    entry_reg_password.bind("<Return>", lambda event: do_register())


    # --- Food Management Window ---
    def open_food_manager():
        food_win = tk.Toplevel(root)
        food_win.title("Manage Foods")
        food_win.geometry("600x850")
        food_win.resizable(True, True)
        food_win.config(bg="white")

        tk.Label(food_win, text="Food List", font=login_title_font, bg="white").pack(pady=10)

        food_listbox = tk.Listbox(food_win, width=50, height=10, font=login_label_font)
        food_listbox.pack(pady=5, padx=10)

        def refresh_food_listbox():
            food_listbox.delete(0, tk.END)
            cur.execute("SELECT name, calories_per_unit FROM foods ORDER BY name ASC")
            for name, cal in cur.fetchall():
                food_listbox.insert(tk.END, f"{name} ({cal} kcal)")

        # Add food section
        add_frame = tk.Frame(food_win, bg="white")
        add_frame.pack(pady=15, padx=10, fill="x")
        
        tk.Label(add_frame, text="Food Name:", font=login_label_font, bg="white").grid(row=0, column=0, sticky="w", padx=5)
        food_name_entry = tk.Entry(add_frame, font=login_label_font, width=20)
        food_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(add_frame, text="Calories/unit:", font=login_label_font, bg="white").grid(row=1, column=0, sticky="w", padx=5)
        food_cal_entry2 = tk.Entry(add_frame, font=login_label_font, width=20)
        food_cal_entry2.grid(row=1, column=1, padx=5, pady=5)

        def add_or_update_food():
            name = food_name_entry.get().strip()
            cal = food_cal_entry2.get().strip()
            if not name or not cal:
                messagebox.showerror("Error", "Please enter food name and calories.")
                return
            try:
                cur.execute("INSERT OR REPLACE INTO foods (name, calories_per_unit) VALUES (?, ?)", (name, cal))
                con.commit()
                refresh_food_listbox()
                refresh_foods()
                messagebox.showinfo("Success", f"Food '{name}' added/updated.")
                food_name_entry.delete(0, tk.END)
                food_cal_entry2.delete(0, tk.END)
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", str(e))

        button_frame = tk.Frame(food_win, bg="white")
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Add/Update Food", font=login_label_font, bg="#0b74ff", fg="white", padx=20, pady=10, command=add_or_update_food).pack(pady=5)

        # Delete food
        def delete_food():
            sel = food_listbox.curselection()
            if not sel:
                messagebox.showerror("Error", "Select a food to delete.")
                return
            food_text = food_listbox.get(sel[0])
            food_name = food_text.split(' (')[0]
            try:
                cur.execute("DELETE FROM foods WHERE name=?", (food_name,))
                con.commit()
                refresh_food_listbox()
                refresh_foods()
                messagebox.showinfo("Deleted", f"Food '{food_name}' deleted.")
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", str(e))

        tk.Button(button_frame, text="Delete Selected Food", font=login_label_font, bg="red", fg="white", padx=20, pady=10, command=delete_food).pack(pady=5)

        refresh_food_listbox()

    # --- End Food Management Window ---

    tracker_label = tk.Label(frame_tracker, text="Calorie Tracker", font=title_font, bg="white")
    tracker_label.pack(pady=20)

    # Daily calorie limit section
    limit_frame = tk.Frame(frame_tracker, bg="white")
    limit_frame.pack(pady=10)
    
    daily_limit_label = tk.Label(limit_frame, text="Daily Limit: 2000 kcal", font=login_label_font, bg="white")
    daily_limit_label.grid(row=0, column=0, padx=10)
    
    today_total_label = tk.Label(limit_frame, text="Today's Total: 0 kcal", font=login_label_font, bg="white", fg="green")
    today_total_label.grid(row=0, column=1, padx=10)
    
    def edit_daily_limit():
        user_id = getattr(root, 'current_user_id', None)
        if not user_id:
            return
        cur.execute("SELECT daily_calorie_limit FROM user_limits WHERE user_id=?", (user_id,))
        result = cur.fetchone()
        current_limit = result[0] if result else 2000
        
        new_limit = tk.simpledialog.askinteger("Edit Daily Limit", f"Enter your daily calorie limit:", initialvalue=current_limit, minvalue=500, maxvalue=10000)
        if new_limit:
            try:
                cur.execute("INSERT OR REPLACE INTO user_limits (user_id, daily_calorie_limit) VALUES (?, ?)", (user_id, new_limit))
                con.commit()
                daily_limit_label.config(text=f"Daily Limit: {new_limit} kcal")
                update_calorie_list()
            except sqlite3.Error as e:
                messagebox.showerror("Database Error", str(e))
    
    tk.Button(limit_frame, text="Edit Limit", font=login_label_font, bg="#0b74ff", fg="white", command=edit_daily_limit).grid(row=0, column=2, padx=10)

    tk.Button(frame_tracker, text="Manage Foods", font=button_font, bg="#0b74ff", fg="white", command=open_food_manager).pack(pady=5)

    # Food selection UI (simplified - no inline add/update)
    food_frame = tk.Frame(frame_tracker, bg="white")
    food_frame.pack(pady=5)

    tk.Label(food_frame, text="Food:", font=login_label_font, bg="white").grid(row=0, column=0, sticky="e")
    food_var = tk.StringVar()
    food_combobox = ttk.Combobox(food_frame, textvariable=food_var, font=entry_font, width=35, state="readonly")
    food_combobox.grid(row=0, column=1, padx=5)

    def refresh_foods():
        user_id = getattr(root, 'current_user_id', None)
        if not user_id:
            cur.execute("SELECT name FROM foods ORDER BY name ASC")
            foods = [row[0] for row in cur.fetchall()]
        else:
            # Get remaining calories for today
            today = datetime.now().strftime("%Y-%m-%d")
            cur.execute("SELECT SUM(calories) FROM calories WHERE user_id=? AND date=?", (user_id, today))
            today_total = cur.fetchone()[0] or 0
            
            cur.execute("SELECT daily_calorie_limit FROM user_limits WHERE user_id=?", (user_id,))
            limit_result = cur.fetchone()
            daily_limit = limit_result[0] if limit_result else 2000
            
            remaining_calories = daily_limit - today_total
            
            # Get foods that fit within remaining calories
            cur.execute("SELECT name, calories_per_unit FROM foods ORDER BY name ASC")
            all_foods = cur.fetchall()
            
            # Only show foods that fit within remaining calories
            foods = [name for name, cal in all_foods if cal <= remaining_calories]
        
        food_combobox['values'] = foods
        if foods:
            food_combobox.current(0)
        else:
            food_var.set("")

    refresh_foods()

    tk.Label(frame_tracker, text="Calories (auto-filled or custom):", font=login_label_font, bg="white").pack()
    calories_entry = tk.Entry(frame_tracker, font=entry_font, width=30)
    calories_entry.pack(pady=5)

    def fill_calories_from_food(*args):
        food = food_var.get().replace(" (over limit)", "")
        if food:
            cur.execute("SELECT calories_per_unit FROM foods WHERE name=?", (food,))
            row = cur.fetchone()
            if row:
                calories_entry.delete(0, tk.END)
                calories_entry.insert(0, str(row[0]))

    food_var.trace_add('write', fill_calories_from_food)

    def add_calorie_entry():
        calories = calories_entry.get().strip()
        food_name = food_var.get().strip().replace(" (over limit)", "")
        user_id = getattr(root, 'current_user_id', None)
        if not calories or not user_id:
            messagebox.showerror("Error", "Please fill in all fields.")
            return
        try:
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # Get food_id if food was selected
            food_id = None
            if food_name:
                cur.execute("SELECT id FROM foods WHERE name=?", (food_name,))
                food_result = cur.fetchone()
                if food_result:
                    food_id = food_result[0]
            
            cur.execute("INSERT INTO calories (user_id, food_id, date, time, calories) VALUES (?, ?, ?, ?, ?)", (user_id, food_id, date_str, time_str, calories))
            con.commit()
            
            # Check daily limit
            cur.execute("SELECT SUM(calories) FROM calories WHERE user_id=? AND date=?", (user_id, date_str))
            today_total = cur.fetchone()[0] or 0
            cur.execute("SELECT daily_calorie_limit FROM user_limits WHERE user_id=?", (user_id,))
            limit_result = cur.fetchone()
            daily_limit = limit_result[0] if limit_result else 2000
            
            if today_total > daily_limit:
                messagebox.showwarning("Limit Exceeded", f"You've exceeded your daily limit!\nTotal: {today_total} kcal / Limit: {daily_limit} kcal")
            else:
                messagebox.showinfo("Success", f"Calorie entry added!\nToday's total: {today_total}/{daily_limit} kcal")
            
            update_calorie_list()
            refresh_foods()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    # Buttons for Add, Update, Delete entries
    entry_button_frame = tk.Frame(frame_tracker, bg="white")
    entry_button_frame.pack(pady=10)

    tk.Button(entry_button_frame, text="Add Entry", font=login_label_font, bg="#0b74ff", fg="white", padx=15, pady=5, command=add_calorie_entry).pack(side=tk.LEFT, padx=5)

    # Listbox with scrollbar - constrained size
    list_frame = tk.Frame(frame_tracker, bg="white")
    list_frame.pack(pady=5, fill="both", expand=True, padx=20)
    
    # Create a container with maximum size constraints
    list_container = tk.Frame(list_frame, bg="white")
    list_container.pack(expand=True, fill="both")
    list_container.pack_propagate(False)
    
    # Set maximum dimensions for the listbox container
    list_container.configure(width=800, height=300)

    scrollbar = tk.Scrollbar(list_container)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    calorie_listbox = tk.Listbox(list_container, width=60, height=12, font=entry_font, yscrollcommand=scrollbar.set)
    calorie_listbox.pack(side=tk.LEFT, fill="both", expand=True)
    
    scrollbar.config(command=calorie_listbox.yview)

    def delete_entry():
        sel = calorie_listbox.curselection()
        if not sel:
            messagebox.showerror("Error", "Select an entry to delete.")
            return
        user_id = getattr(root, 'current_user_id', None)
        if not user_id:
            return
        try:
            # Get entry details from selection
            entry_index = sel[0]
            cur.execute("SELECT id FROM calories WHERE user_id=? ORDER BY date DESC, time DESC", (user_id,))
            all_ids = [row[0] for row in cur.fetchall()]
            if entry_index < len(all_ids):
                entry_id = all_ids[entry_index]
                cur.execute("DELETE FROM calories WHERE id=?", (entry_id,))
                con.commit()
                messagebox.showinfo("Deleted", "Entry deleted successfully.")
                update_calorie_list()
                refresh_foods()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def update_entry():
        sel = calorie_listbox.curselection()
        if not sel:
            messagebox.showerror("Error", "Select an entry to update.")
            return
        user_id = getattr(root, 'current_user_id', None)
        if not user_id:
            return
        try:
            # Get entry details from selection
            entry_index = sel[0]
            cur.execute("SELECT c.id, f.name, c.calories FROM calories c LEFT JOIN foods f ON c.food_id = f.id WHERE c.user_id=? ORDER BY c.date DESC, c.time DESC", (user_id,))
            all_entries = cur.fetchall()
            if entry_index < len(all_entries):
                entry_id, food_name, old_calories = all_entries[entry_index]
                
                # Create update dialog
                update_win = tk.Toplevel(root)
                update_win.title("Update Entry")
                update_win.geometry("400x250")
                update_win.config(bg="white")
                
                tk.Label(update_win, text="Update Calorie Entry", font=login_title_font, bg="white").pack(pady=20)
                
                tk.Label(update_win, text="Food Name:", font=login_label_font, bg="white").pack()
                food_entry = tk.Entry(update_win, font=entry_font)
                food_entry.insert(0, food_name or "")
                food_entry.pack(pady=5)
                
                tk.Label(update_win, text="Calories:", font=login_label_font, bg="white").pack()
                cal_entry = tk.Entry(update_win, font=entry_font)
                cal_entry.insert(0, str(old_calories))
                cal_entry.pack(pady=5)
                
                def save_update():
                    new_food_name = food_entry.get().strip()
                    new_calories = cal_entry.get().strip()
                    if not new_calories:
                        messagebox.showerror("Error", "Calories cannot be empty.")
                        return
                    try:
                        # Get food_id if food was entered
                        new_food_id = None
                        if new_food_name:
                            cur.execute("SELECT id FROM foods WHERE name=?", (new_food_name,))
                            food_result = cur.fetchone()
                            if food_result:
                                new_food_id = food_result[0]
                        
                        cur.execute("UPDATE calories SET food_id=?, calories=? WHERE id=?", (new_food_id, new_calories, entry_id))
                        con.commit()
                        messagebox.showinfo("Success", "Entry updated successfully.")
                        update_win.destroy()
                        update_calorie_list()
                        refresh_foods()
                    except sqlite3.Error as e:
                        messagebox.showerror("Database Error", str(e))
                
                tk.Button(update_win, text="Save", font=button_font, bg="#0b74ff", fg="white", command=save_update).pack(pady=10)
                tk.Button(update_win, text="Cancel", font=login_label_font, bg="gray", fg="white", command=update_win.destroy).pack(pady=5)
                
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    tk.Button(entry_button_frame, text="Update Entry", font=login_label_font, bg="orange", fg="white", padx=15, pady=5, command=update_entry).pack(side=tk.LEFT, padx=5)
    tk.Button(entry_button_frame, text="Delete Entry", font=login_label_font, bg="red", fg="white", padx=15, pady=5, command=delete_entry).pack(side=tk.LEFT, padx=5)

    def update_calorie_list():
        calorie_listbox.delete(0, tk.END)
        user_id = getattr(root, 'current_user_id', None)
        if not user_id:
            return
        
        # Get today's total
        today = datetime.now().strftime("%Y-%m-%d")
        cur.execute("SELECT SUM(calories) FROM calories WHERE user_id=? AND date=?", (user_id, today))
        today_total = cur.fetchone()[0] or 0
        
        # Get daily limit
        cur.execute("SELECT daily_calorie_limit FROM user_limits WHERE user_id=?", (user_id,))
        limit_result = cur.fetchone()
        daily_limit = limit_result[0] if limit_result else 2000
        
        # Update labels
        daily_limit_label.config(text=f"Daily Limit: {daily_limit} kcal")
        today_total_label.config(text=f"Today's Total: {today_total} kcal")
        
        # Change color based on limit
        if today_total > daily_limit:
            today_total_label.config(fg="red")
        elif today_total > daily_limit * 0.8:
            today_total_label.config(fg="orange")
        else:
            today_total_label.config(fg="green")
        
        cur.execute("SELECT c.date, c.time, f.name, c.calories FROM calories c LEFT JOIN foods f ON c.food_id = f.id WHERE c.user_id=? ORDER BY c.date DESC, c.time DESC", (user_id,))
        for row in cur.fetchall():
            calorie_listbox.insert(tk.END, f"{row[0]} {row[1]} | {row[2] or '-'}: {row[3]} kcal")
        
        # Refresh food dropdown to reflect new remaining calories
        refresh_foods()

    adjust_font_on_resize()
    show_home()
    root.mainloop()



    


    






if __name__ == "__main__":
    main()
