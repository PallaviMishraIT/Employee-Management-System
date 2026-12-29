import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import database as db

CARDS = [("👥 Total employees", "SELECT COUNT(*) FROM employees"),
    ("✅ Active employees", "SELECT COUNT(*) FROM employees WHERE status='Active'"),
    ("🏢 Departments", "SELECT COUNT(*) FROM departments"),
    ("🕒 Present today", "SELECT COUNT(*) FROM attendance WHERE work_date=CURDATE()"),
    ("📅 Pending leaves", "SELECT COUNT(*) FROM leaves WHERE status='Pending'"),
    ("💰 Payroll this month (₹)", "SELECT printf('%.2f',COALESCE(SUM(net),0)) FROM payroll WHERE pay_month=strftime('%Y-%m',CURDATE())")]

def page(parent, user):
    frame = ttk.Frame(parent, padding=20)
    ttk.Label(frame, text=f"Welcome, {user['name']}", style="Title.TLabel").grid(row=0, column=0, columnspan=3, sticky="w", pady=10)
    if user["role"] == "Employee":
        ttk.Label(frame, text="Open My Profile to see your employment details.").grid(row=1, column=0, sticky="w")
        return frame
    for i, (title, sql) in enumerate(CARDS):
        card = tk.Frame(frame, bg="#eef3fb", padx=20, pady=18)
        card.grid(row=1 + i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
        tk.Label(card, text=title, bg="#eef3fb", fg="#41506b", font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(card, text=db.query(sql)[0][0], bg="#eef3fb", fg="#0b1f3a", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        frame.columnconfigure(i % 3, weight=1)
    figure = Figure(figsize=(8, 2.8), layout="constrained")
    for i, (title, sql) in enumerate((
            ("Employees by department", "SELECT d.name,COUNT(e.id) FROM departments d LEFT JOIN employees e ON e.department_id=d.id GROUP BY d.id,d.name"),
            ("Leave requests by status", "SELECT status,COUNT(*) FROM leaves GROUP BY status"))):
        rows = db.query(sql)
        axis = figure.add_subplot(1, 2, i + 1)
        axis.bar([str(r[0]) for r in rows], [r[1] for r in rows], color="#1d4477")
        axis.set_title(title); axis.tick_params(axis="x", labelsize=8)
    FigureCanvasTkAgg(figure, frame).get_tk_widget().grid(row=3, column=0, columnspan=3, sticky="nsew", pady=10)
    frame.rowconfigure(3, weight=1)
    return frame
