import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from decimal import Decimal, InvalidOperation
import sqlite3
import database as db
from auth import hash_password

NAVY, BG = "#0b1f3a", "#ffffff"

def field(col, label, kind="text", required=True, choices=None):
    return dict(col=col, label=label, kind=kind, required=required, choices=choices)

def clean(f, text, editing):
    text = text if f["kind"] == "password" else text.strip()
    label, kind = f["label"], f["kind"]
    if not text:
        if f["required"] and not (kind == "password" and editing):
            raise ValueError(f"{label} is required.")
        return None
    if kind == "email" and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
        raise ValueError("Enter a valid email address.")
    if kind == "phone" and not re.fullmatch(r"\+?\d{10,14}", text):
        raise ValueError("Phone must have 10-14 digits.")
    if kind == "date":
        return date.fromisoformat(text).isoformat()
    if kind == "number":
        try:
            value = Decimal(text)
        except InvalidOperation:
            raise ValueError(f"{label} must be a number.")
        if not value.is_finite() or value < 0:
            raise ValueError(f"{label} cannot be negative.")
    if kind == "password":
        if len(text) < 8:
            raise ValueError("Password needs at least 8 characters.")
        return hash_password(text)
    return text

def explain(error):
    text = str(error)
    if "UNIQUE constraint" in text:
        return "A record with these unique details already exists."
    if "FOREIGN KEY constraint" in text:
        return "This record is in use and cannot be deleted."
    return text

def dialog(parent, title, fields, on_save, old=None):
    win = tk.Toplevel(parent); win.title(title); win.configure(bg=BG, padx=20, pady=15)
    win.transient(parent.winfo_toplevel()); win.grab_set()
    inputs = []
    for i, (f, value) in enumerate(zip(fields, old or [None] * len(fields))):
        ttk.Label(win, text=f["label"] + (" *" if f["required"] else "")).grid(row=i, column=0, sticky="w", pady=4)
        mapping = None
        if f["choices"]:
            pairs = db.query(f["choices"]) if isinstance(f["choices"], str) else [(c, c) for c in f["choices"]]
            mapping = {str(label): key for key, label in pairs}
            w = ttk.Combobox(win, values=([] if f["required"] else [""]) + list(mapping), state="readonly", width=30)
            w.set(next((l for l, k in mapping.items() if k == value), ""))
        else:
            w = ttk.Entry(win, width=33, show="*" if f["kind"] == "password" else "")
            if value is not None and f["kind"] != "password": w.insert(0, str(value))
        w.grid(row=i, column=1, padx=10)
        inputs.append((f, w, mapping))

    def save():
        try:
            data = {}
            for f, w, mapping in inputs:
                value = mapping.get(w.get()) if mapping else None
                if value is None:
                    value = clean(f, w.get(), old is not None)
                if not (f["kind"] == "password" and value is None):
                    data[f["col"]] = value
            on_save(data)
            win.destroy()
        except (ValueError, sqlite3.Error) as e:
            messagebox.showerror("Cannot save", explain(e), parent=win)
    ttk.Button(win, text="Save", command=save).grid(row=len(inputs), column=1, sticky="e", pady=10, padx=10)
    ttk.Label(win, text="Dates: YYYY-MM-DD").grid(row=len(inputs), column=0, sticky="w")

class CrudPage(ttk.Frame):
    """Searchable table. Add/Edit/Delete unless readonly; extra buttons get the page."""
    def __init__(self, parent, title, table, fields, list_sql, headings, guard=None, params=(), readonly=False, buttons=()):
        super().__init__(parent, padding=15)
        self.table, self.fields, self.sql, self.guard, self.params = table, fields, list_sql, guard, params
        ttk.Label(self, text=title, style="Title.TLabel").pack(anchor="w")
        bar = ttk.Frame(self); bar.pack(fill="x", pady=8)
        self.search = tk.StringVar()
        ttk.Label(bar, text="Search").pack(side="left")
        ttk.Entry(bar, textvariable=self.search, width=18).pack(side="left", padx=5)
        self.column = ttk.Combobox(bar, values=["All columns", *headings], state="readonly", width=14)
        self.column.current(0); self.column.pack(side="left")
        self.search.trace_add("write", lambda *_: self.show())
        self.column.bind("<<ComboboxSelected>>", lambda _: self.show())
        actions = ttk.Frame(self); actions.pack(fill="x", pady=(0, 8))
        if not readonly:
            for text, command in (("＋ Add", self.form), ("Edit", self.edit), ("Delete", self.delete)):
                ttk.Button(actions, text=text, command=command).pack(side="left", padx=3)
        for text, command in buttons:
            ttk.Button(actions, text=text, command=lambda c=command: self.act(c)).pack(side="left", padx=3)
        ttk.Button(actions, text="Refresh", command=self.load).pack(side="right")
        self.tree = ttk.Treeview(self, columns=headings, show="headings")
        for h in headings:
            self.tree.heading(h, text=h); self.tree.column(h, width=110)
        scroll = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=scroll.set)
        self.tree.pack(fill="both", expand=True); scroll.pack(fill="x")
        self.load()

    def act(self, command):
        try:
            command(self)
        except (ValueError, OSError, sqlite3.Error) as e:
            messagebox.showerror("Error", explain(e))

    def load(self):
        self.rows = db.query(self.sql, self.params)
        self.show()

    def show(self):
        self.tree.delete(*self.tree.get_children())
        term, col = self.search.get().lower(), self.column.current()
        self.visible = []
        for row in self.rows:
            values = ["" if v is None else v for v in row[1:]]
            target = values if col == 0 else [values[col - 1]]
            if any(term in str(v).lower() for v in target):
                self.visible.append(values)
                self.tree.insert("", "end", iid=row[0], values=values)

    def selected(self):
        if not self.tree.selection():
            messagebox.showwarning("Select", "Select a record first.")
            return None
        return int(self.tree.selection()[0])

    def edit(self):
        rid = self.selected()
        if rid: self.form(rid)

    def delete(self):
        rid = self.selected()
        if not rid or not messagebox.askyesno("Confirm", "Delete the selected record and its linked data?"):
            return
        try:
            if self.guard: self.guard(rid, None)
            db.run(f"DELETE FROM {self.table} WHERE id=%s", (rid,))
            self.load()
        except (ValueError, sqlite3.Error) as e:
            messagebox.showerror("Cannot delete", explain(e))

    def form(self, rid=None):
        cols = [f["col"] for f in self.fields]
        old = db.query(f"SELECT {','.join(cols)} FROM {self.table} WHERE id=%s", (rid,))[0] if rid else None

        def save(data):
            if self.guard and rid: self.guard(rid, data)
            if rid:
                sets = ",".join(f"{c}=%s" for c in data)
                db.run(f"UPDATE {self.table} SET {sets} WHERE id=%s", (*data.values(), rid))
            else:
                db.run(f"INSERT INTO {self.table}({','.join(data)}) VALUES({','.join(['%s'] * len(data))})", tuple(data.values()))
            self.load()
        dialog(self, "Edit" if rid else "Add", self.fields, save, old)

def own(user, column="e.id"):
    """WHERE clause and params limiting employees to their own rows."""
    if user["role"] == "Employee":
        return f" WHERE {column}=%s", (user["employee_id"],)
    return "", ()

def linked(user):
    if not user["employee_id"]:
        raise ValueError("Your account is not linked to an employee record.")
    return user["employee_id"]

EMPLOYEES = "SELECT id,CONCAT(code,' - ',name) FROM employees WHERE status='Active' ORDER BY code"
