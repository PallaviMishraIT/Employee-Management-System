from tkinter import ttk
import database as db
import attendance, payroll
from utilities import CrudPage, field

SELECT = """SELECT e.id,e.code,e.name,e.email,e.phone,d.name,g.title,e.join_date,e.salary,e.status FROM employees e
JOIN departments d ON d.id=e.department_id JOIN designations g ON g.id=e.designation_id"""
HEADINGS = ["Code", "Name", "Email", "Phone", "Department", "Designation", "Joined", "Salary", "Status"]

def page(parent, user):
    return CrudPage(parent, "Employees", "employees", [
        field("code", "Employee code"), field("name", "Full name"), field("email", "Email", "email"),
        field("phone", "Phone", "phone", False),
        field("department_id", "Department", choices="SELECT id,name FROM departments ORDER BY name"),
        field("designation_id", "Designation", choices="SELECT id,title FROM designations ORDER BY title"),
        field("join_date", "Joining date", "date"), field("salary", "Monthly salary", "number"),
        field("status", "Status", choices=["Active", "Inactive"])], SELECT + " ORDER BY e.code", HEADINGS)

def profile(parent, user):
    book = ttk.Notebook(parent)
    frame = ttk.Frame(book, padding=20)
    book.add(frame, text="Details")
    for title, module in (("Attendance", attendance), ("Salary history", payroll)):
        book.add(module.page(book, dict(user, role="Employee")), text=title)
    ttk.Label(frame, text="My Profile", style="Title.TLabel").grid(row=0, column=0, sticky="w", columnspan=2, pady=10)
    rows = db.query(SELECT + " WHERE e.id=%s", (user["employee_id"],))
    if not rows:
        ttk.Label(frame, text="No employee record is linked. Ask your Admin.").grid(row=1, column=0)
        return book
    for i, (label, value) in enumerate(zip(HEADINGS, rows[0][1:]), 1):
        ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", pady=4, padx=(0, 30))
        ttk.Label(frame, text=value or "-").grid(row=i, column=1, sticky="w")
    return book
