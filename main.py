import tkinter as tk
from tkinter import ttk, messagebox
import auth, dashboard, department, designation, employee, users
import attendance, leave, payroll, performance, recruitment, reports
import announcement, notifications, documents, settings
import database
from utilities import NAVY, BG

ALL, STAFF = ("Admin", "HR Manager", "Employee"), ("Admin", "HR Manager")
MENU = [("⌂  Dashboard", dashboard.page, ALL), ("👥  Employees", employee.page, STAFF),
    ("🏢  Departments", department.page, STAFF), ("💼  Designations", designation.page, STAFF),
    ("🕒  Attendance", attendance.page, ALL), ("📅  Leave", leave.page, ALL), ("💰  Payroll", payroll.page, ALL),
    ("⭐  Performance", performance.page, ALL), ("🔍  Recruitment", recruitment.page, STAFF), ("📊  Reports", reports.page, STAFF),
    ("📁  Documents", documents.page, ALL), ("📢  Announcements", announcement.page, ALL), ("🔔  Notifications", notifications.page, ALL),
    ("⚙  Settings", settings.page, ("Admin",)), ("👤  My Profile", employee.profile, ALL), ("🔑  User Accounts", users.page, ("Admin",))]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Employee Management System"); self.geometry("1200x730"); self.configure(bg=BG)
        style = ttk.Style(self); style.theme_use("clam")
        style.configure(".", background=BG, font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground=NAVY)
        style.configure("TButton", background=NAVY, foreground="white", padding=6)
        style.map("TButton", background=[("active", "#1d4477")])
        style.configure("Treeview", rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        self.show_login()

    def report_callback_exception(self, exc, value, tb):
        messagebox.showerror("Error", str(value))

    def clear(self):
        for w in self.winfo_children(): w.destroy()

    def show_login(self):
        self.clear()
        try:
            database.init()
            setup = auth.needs_admin()
        except Exception as e:
            messagebox.showerror("Could not open the database", str(e)); self.destroy(); return
        box = ttk.Frame(self, padding=30); box.place(relx=.5, rely=.45, anchor="center")
        ttk.Label(box, text="Create Admin Account" if setup else "EMS Login", style="Title.TLabel").pack(pady=10)
        entries = []
        for label, mask in (("Username", ""), ("Password", "*")):
            ttk.Label(box, text=label).pack(anchor="w")
            entry = ttk.Entry(box, width=32, show=mask); entry.pack(pady=(0, 8)); entries.append(entry)

        def submit(_=None):
            name, password = entries[0].get().strip(), entries[1].get()
            try:
                if setup:
                    auth.create_admin(name, password)
                user = auth.login(name, password)
                if user: self.show_app(user)
                else: messagebox.showerror("Login failed", "Wrong username or password.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        ttk.Button(box, text="Create and sign in" if setup else "Sign in", command=submit).pack(fill="x", pady=8)
        for entry in entries: entry.bind("<Return>", submit)
        entries[0].focus()

    def show_app(self, user):
        self.clear()
        side = tk.Frame(self, bg=NAVY, width=220); side.pack(side="left", fill="y"); side.pack_propagate(False)
        content = ttk.Frame(self); content.pack(side="right", fill="both", expand=True)

        def open_page(builder):
            for w in content.winfo_children(): w.destroy()
            builder(content, user).pack(fill="both", expand=True)

        def button(text, command):
            tk.Button(side, text=text, command=command, bg=NAVY, fg="white", activebackground="#1d4477",
                      activeforeground="white", relief="flat", anchor="w", padx=18, pady=2,
                      font=("Segoe UI", 11), cursor="hand2").pack(fill="x")
        tk.Label(side, text=f"EMS\n{user['role']}", bg=NAVY, fg="white", font=("Segoe UI", 15, "bold"), pady=8).pack()
        for text, builder, roles in MENU:
            if user["role"] in roles:
                button(text, lambda b=builder: open_page(b))
        button("🔒  Change Password", lambda: auth.change_password(self, user))
        button("⎋  Logout", self.show_login)
        open_page(dashboard.page)

if __name__ == "__main__":
    App().mainloop()
