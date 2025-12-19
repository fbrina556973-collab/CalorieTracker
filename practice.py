import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import datetime
import os

DATA_FILE = "calorie_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"foods": {}, "logs": []}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

root = tk.Tk()
root.title("Calorie Tracker")
root.geometry("700x550")
root.config(bg="white")

# ---------------------------------------------------
# FONT EDIT: Adjustable fonts
# ---------------------------------------------------
title_font = font.Font(family="Arial", size=30, weight="bold")
subtitle_font = font.Font(family="Arial", size=14)
login_title_font = font.Font(family="Arial", size=24, weight="bold")
login_label_font = font.Font(family="Arial", size=12)

def adjust_font(size):
    size = int(size)
    title_font.config(size=size)
    subtitle_font.config(size=int(size * 0.5))
    login_title_font.config(size=int(size * 0.8))
    login_label_font.config(size=int(size * 0.5))

font_slider = tk.Scale(root, from_=10, to=60, orient="horizontal",
                       label="Adjust Font Size", command=adjust_font)
font_slider.pack()
# ---------------------------------------------------

frame_home = tk.Frame(root, bg="#0b74ff")
frame_login = tk.Frame(root, bg="white")
frame_tracker = tk.Frame(root, bg="white")

def show_home():
    frame_login.pack_forget()
    frame_tracker.pack_forget()
    frame_home.pack(fill="both", expand=True)

def show_login():
    frame_home.pack_forget()
    frame_tracker.pack_forget()
    frame_login.pack(fill="both", expand=True)

def show_tracker():
    frame_home.pack_forget()
    frame_login.pack_forget()
    frame_tracker.pack(fill="both", expand=True)

# ---------------------------------------------------
# HOME PAGE WITH ADJUSTABLE FONTS
# ---------------------------------------------------
title = tk.Label(frame_home, text="Nutrition tracking\nfor real life",
                 font=title_font, fg="white", bg="#0b74ff")
title.pack(pady=70)

subtitle = tk.Label(frame_home,
                    text="Track your food, calories, and progress.",
                    font=subtitle_font, fg="white", bg="#0b74ff")
subtitle.pack()

btn_start = tk.Button(frame_home, text="START TODAY",
                      font=("Arial", 16, "bold"),
                      bg="white", fg="#0b74ff",
                      width=20, command=show_login)
btn_start.pack(pady=40)

# ---------------------------------------------------
# LOGIN PAGE WITH ADJUSTABLE FONTS
# ---------------------------------------------------
tk.Label(frame_login, text="Tell us about yourself",
         font=login_title_font, bg="white").pack(pady=30)

tk.Label(frame_login, text="Full Name:", bg="white",
         font=login_label_font).pack()
entry_name = tk.Entry(frame_login, width=30, font=("Arial", 14))
entry_name.pack(pady=5)

tk.Label(frame_login, text="Location:", bg="white",
         font=login_label_font).pack()
entry_location = tk.Entry(frame_login, width=30, font=("Arial", 14))
entry_location.pack(pady=5)

def login_continue():
    if entry_name.get().strip() == "":
        messagebox.showerror("Error", "Please enter your name.")
        return

    messagebox.showinfo("Welcome", f"Hello {entry_name.get()}!")
    show_tracker()

btn_continue = tk.Button(frame_login, text="Continue",
                         font=("Arial", 14), bg="black", fg="white",
                         width=20, command=login_continue)
btn_continue.pack(pady=30)

# ENTER LISTENER
frame_login.bind("<Return>", lambda event: login_continue())
entry_name.bind("<Return>", lambda event: login_continue())
entry_location.bind("<Return>", lambda event: login_continue())

# ---------------------------------------------------
# TRACKER PAGE (unchanged)
# ---------------------------------------------------
frame_food = tk.LabelFrame(frame_tracker, text="Add Food", padx=10, pady=10, bg="white")
frame_food.pack(fill="x", padx=10, pady=10)

tk.Label(frame_food, text="Food Name:", bg="white").grid(row=0, column=0, sticky="w")
entry_food = tk.Entry(frame_food, width=25)
entry_food.grid(row=0, column=1, padx=5)

tk.Label(frame_food, text="Calories per serving:", bg="white").grid(row=1, column=0, sticky="w")
entry_cal = tk.Entry(frame_food, width=25)
entry_cal.grid(row=1, column=1, padx=5)

def add_food():
    name = entry_food.get().strip()
    calories = entry_cal.get().strip()

    if not name or not calories.isdigit():
        messagebox.showerror("Error", "Invalid food name or calories.")
        return

    data["foods"][name] = int(calories)
    save_data()
    update_food_list()
    entry_food.delete(0, tk.END)
    entry_cal.delete(0, tk.END)

btn_add_food = tk.Button(frame_food, text="Add Food", command=add_food, bg="#4CAF50", fg="white")
btn_add_food.grid(row=2, column=0, columnspan=2, pady=5)

frame_log = tk.LabelFrame(frame_tracker, text="Log Meal", padx=10, pady=10, bg="white")
frame_log.pack(fill="x", padx=10, pady=10)

food_var = tk.StringVar()
food_dropdown = ttk.Combobox(frame_log, textvariable=food_var, width=40)
food_dropdown.grid(row=0, column=0, padx=5, pady=5)

def update_food_list():
    food_dropdown["values"] = list(data["foods"].keys())

update_food_list()

tk.Label(frame_log, text="Quantity:", bg="white").grid(row=1, column=0)
entry_qty = tk.Entry(frame_log, width=10)
entry_qty.grid(row=1, column=1, padx=5)
entry_qty.insert(0, "1")

def log_meal():
    food = food_var.get()
    qty = entry_qty.get()

    if food not in data["foods"] or not qty.replace(".", "", 1).isdigit():
        messagebox.showerror("Error", "Invalid food or quantity.")
        return

    cal = data["foods"][food] * float(qty)
    entry = {
        "food": food,
        "quantity": float(qty),
        "calories": cal,
        "date": str(datetime.date.today())
    }
    data["logs"].append(entry)
    save_data()
    update_log_list()
    update_summary()

btn_log = tk.Button(frame_log, text="Log Meal", command=log_meal, bg="#2196F3", fg="white")
btn_log.grid(row=2, column=0, columnspan=2, pady=5)

frame_log.bind("<Return>", lambda event: log_meal())
entry_qty.bind("<Return>", lambda event: log_meal())

frame_list = tk.LabelFrame(frame_tracker, text="Today's Logs", padx=10, pady=10, bg="white")
frame_list.pack(fill="both", expand=True, padx=10, pady=10)

log_list = tk.Listbox(frame_list, height=10, width=80)
log_list.pack(side="left", fill="y")

scroll = tk.Scrollbar(frame_list, orient="vertical")
scroll.pack(side="right", fill="y")
log_list.config(yscrollcommand=scroll.set)
scroll.config(command=log_list.yview)

def update_log_list():
    log_list.delete(0, tk.END)
    today = str(datetime.date.today())
    for entry in data["logs"]:
        if entry["date"] == today:
            log_list.insert(tk.END, f"{entry['food']} x{entry['quantity']} = {entry['calories']} kcal")

update_log_list()

frame_summary = tk.LabelFrame(frame_tracker, text="Daily Summary", padx=10, pady=10, bg="white")
frame_summary.pack(fill="x", padx=10, pady=10)

label_total = tk.Label(frame_summary, text="Total Calories: 0", font=("Arial", 14), bg="white")
label_total.pack()

def update_summary():
    today = str(datetime.date.today())
    total = sum(e["calories"] for e in data["logs"] if e["date"] == today)
    label_total.config(text=f"Total Calories: {total:.2f}")

update_summary()

def reset_logs():
    if messagebox.askyesno("Confirm", "Clear all logs for today?"):
        today = str(datetime.date.today())
        data["logs"] = [e for e in data["logs"] if e["date"] != today]
        save_data()
        update_log_list()
        update_summary()

btn_reset = tk.Button(frame_tracker, text="Clear Today's Logs",
                      command=reset_logs, bg="#f44336", fg="white")
btn_reset.pack(pady=10)

show_home()
root.mainloop()
