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
# FONT EDIT: Adjustable fonts for responsive UI
# ---------------------------------------------------
title_font = font.Font(family="Arial", size=30, weight="bold")
subtitle_font = font.Font(family="Arial", size=14)
login_title_font = font.Font(family="Arial", size=24, weight="bold")
login_label_font = font.Font(family="Arial", size=12)
button_font = font.Font(family="Arial", size=16, weight="bold")
entry_font = font.Font(family="Arial", size=14)

def adjust_font_on_resize(event=None):
    # Get the width and height of the window
    width = root.winfo_width()
    height = root.winfo_height()

    # Calculate font sizes based on window size (width in this case)
    new_title_font_size = max(20, int(width * 0.05))  # 5% of window width, min 20
    new_subtitle_font_size = max(10, int(new_title_font_size * 0.6))  # 60% of title
    new_login_title_font_size = max(16, int(new_title_font_size * 0.8))  # 80% of title
    new_login_label_font_size = max(10, int(new_subtitle_font_size * 0.7))  # 70% of subtitle
    new_button_font_size = max(11, int(new_login_label_font_size * 1.3))  # 130% of label
    new_entry_font_size = max(10, int(new_login_label_font_size * 1.2))  # 120% of label

    # Update fonts
    title_font.config(size=new_title_font_size)
    subtitle_font.config(size=new_subtitle_font_size)
    login_title_font.config(size=new_login_title_font_size)
    login_label_font.config(size=new_login_label_font_size)
    button_font.config(size=new_button_font_size)
    entry_font.config(size=new_entry_font_size)

root.bind("<Configure>", adjust_font_on_resize)


title = tk.Label(frame_home, text="Nutrition tracking\nfor real life",
                 font=title_font, fg="white", bg="#0b74ff")
title.pack(pady=70)

subtitle = tk.Label(frame_home,
                    text="Track your food, calories, and progress.",
                    font=subtitle_font, fg="white", bg="#0b74ff")
subtitle.pack()

btn_start = tk.Button(frame_home, text="START TODAY",
                      font=button_font,
                      bg="white", fg="#0b74ff",
                      padx=20, pady=10, command=show_login)
btn_start.pack(pady=40)

# Create centered container frame for login form
login_container = tk.Frame(frame_login, bg="white")
login_container.pack(expand=True, fill="both", padx=20)

tk.Label(login_container, text="Tell us about yourself",
         font=login_title_font, bg="white").pack(pady=30)

tk.Label(login_container, text="Full Name:", bg="white",
         font=login_label_font).pack()
entry_name = tk.Entry(login_container, font=entry_font)
entry_name.pack(pady=5, padx=20, fill="x")

tk.Label(login_container, text="Location:", bg="white",
         font=login_label_font).pack(pady=(15, 0))
entry_location = tk.Entry(login_container, font=entry_font)
entry_location.pack(pady=5, padx=20, fill="x")

def login_continue():
    if entry_name.get().strip() == "":
        messagebox.showerror("Error", "Please enter your name.")
        return

    messagebox.showinfo("Welcome", f"Hello {entry_name.get()}!")
    show_tracker()

btn_continue = tk.Button(login_container, text="Continue",
                         font=button_font, bg="black", fg="white",
                         padx=20, pady=10, command=login_continue)
btn_continue.pack(pady=30)

login_container.bind("<Return>", lambda event: login_continue())
entry_name.bind("<Return>", lambda event: login_continue())
entry_location.bind("<Return>", lambda event: login_continue())


adjust_font_on_resize()

show_home()
root.mainloop()
