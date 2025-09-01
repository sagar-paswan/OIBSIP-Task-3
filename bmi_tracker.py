import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
conn = sqlite3.connect("bmi_tracker.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE)""")
cursor.execute("""CREATE TABLE IF NOT EXISTS bmi_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    date TEXT,
                    weight REAL,
                    height REAL,
                    bmi REAL,
                    FOREIGN KEY(user_id) REFERENCES users(id))""")
conn.commit()

def add_user():
    name = name_entry.get().strip()
    if not name:
        messagebox.showerror("Error", "Please enter a user name.")
        return
    try:
        cursor.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
        load_users()
        messagebox.showinfo("Success", f"User '{name}' added!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "User already exists.")

def load_users():
    cursor.execute("SELECT name FROM users")
    users = [row[0] for row in cursor.fetchall()]
    user_combo['values'] = users

def calculate_bmi():
    try:
        weight = float(weight_entry.get())
        height_cm = float(height_entry.get())
        if not (20 <= weight <= 300 and 100 <= height_cm <= 250):
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter valid weight (20-300 kg) and height (100-250 cm).")
        return
    
    height_m = height_cm / 100
    bmi = round(weight / (height_m ** 2), 2)
    
    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"
    
    result_label.config(text=f"BMI: {bmi} ({category})")
    return bmi

def save_record():
    user_name = user_combo.get()
    if not user_name:
        messagebox.showerror("Error", "Select a user.")
        return
    bmi = calculate_bmi()
    if bmi is None:
        return
    
    cursor.execute("SELECT id FROM users WHERE name=?", (user_name,))
    user_id = cursor.fetchone()[0]
    
    cursor.execute("INSERT INTO bmi_records (user_id, date, weight, height, bmi) VALUES (?, ?, ?, ?, ?)",
                   (user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    float(weight_entry.get()), float(height_entry.get()), bmi))
    conn.commit()
    messagebox.showinfo("Success", "Record saved.")

def view_history():
    user_name = user_combo.get()
    if not user_name:
        messagebox.showerror("Error", "Select a user.")
        return
    
    cursor.execute("SELECT id FROM users WHERE name=?", (user_name,))
    user_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT date, weight, height, bmi FROM bmi_records WHERE user_id=? ORDER BY date", (user_id,))
    records = cursor.fetchall()
    
    history_window = tk.Toplevel(root)
    history_window.title(f"{user_name} - BMI History")
    cols = ("Date", "Weight (kg)", "Height (cm)", "BMI")
    tree = ttk.Treeview(history_window, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
    for rec in records:
        tree.insert("", tk.END, values=rec)
    tree.pack(fill=tk.BOTH, expand=True)

def plot_trend():
    user_name = user_combo.get()
    if not user_name:
        messagebox.showerror("Error", "Select a user.")
        return
    
    cursor.execute("SELECT id FROM users WHERE name=?", (user_name,))
    user_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT date, bmi FROM bmi_records WHERE user_id=? ORDER BY date", (user_id,))
    data = cursor.fetchall()
    if not data:
        messagebox.showerror("Error", "No records to plot.")
        return
    
    dates = [datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S") for row in data]
    bmis = [row[1] for row in data]
    
    plt.figure(figsize=(8, 4))
    plt.plot(dates, bmis, marker='o', label="BMI")
    plt.axhline(18.5, color='blue', linestyle='--', label="Underweight/Normal")
    plt.axhline(25, color='orange', linestyle='--', label="Normal/Overweight")
    plt.axhline(30, color='red', linestyle='--', label="Overweight/Obese")
    plt.title(f"BMI Trend for {user_name}")
    plt.xlabel("Date")
    plt.ylabel("BMI")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

root = tk.Tk()
root.title("Advanced BMI Tracker")

tk.Label(root, text="User Name:").grid(row=0, column=0, padx=5, pady=5)
name_entry = tk.Entry(root)
name_entry.grid(row=0, column=1, padx=5, pady=5)
tk.Button(root, text="Add User", command=add_user).grid(row=0, column=2, padx=5)

tk.Label(root, text="Select User:").grid(row=1, column=0, padx=5, pady=5)
user_combo = ttk.Combobox(root, state="readonly")
user_combo.grid(row=1, column=1, padx=5, pady=5)
tk.Button(root, text="Load Users", command=load_users).grid(row=1, column=2, padx=5)

tk.Label(root, text="Weight (kg):").grid(row=2, column=0, padx=5, pady=5)
weight_entry = tk.Entry(root)
weight_entry.grid(row=2, column=1, padx=5, pady=5)

tk.Label(root, text="Height (cm):").grid(row=3, column=0, padx=5, pady=5)
height_entry = tk.Entry(root)
height_entry.grid(row=3, column=1, padx=5, pady=5)

tk.Button(root, text="Calculate BMI", command=calculate_bmi).grid(row=4, column=0, columnspan=3, pady=5)
result_label = tk.Label(root, text="")
result_label.grid(row=5, column=0, columnspan=3, pady=5)

tk.Button(root, text="Save Record", command=save_record).grid(row=6, column=0, padx=5, pady=5)
tk.Button(root, text="View History", command=view_history).grid(row=6, column=1, padx=5, pady=5)
tk.Button(root, text="Plot Trend", command=plot_trend).grid(row=6, column=2, padx=5, pady=5)

root.mainloop()
