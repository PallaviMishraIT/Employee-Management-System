import re
from decimal import Decimal
from tkinter import filedialog, messagebox
import database as db
import reports
from utilities import CrudPage, dialog, field, own, EMPLOYEES

SQL = """SELECT p.id,e.name,p.pay_month,p.basic,p.allowances,p.bonus,p.deductions,p.net
FROM payroll p JOIN employees e ON e.id=p.employee_id"""
HEADINGS = ["Employee", "Month", "Basic", "Allowances", "Bonus", "Deductions", "Net"]

def generate(page):
    def save(d):
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", d["pay_month"]):
            raise ValueError("Month must be YYYY-MM.")
        emp = d["employee_id"]
        basic = db.query("SELECT salary FROM employees WHERE id=%s", (emp,))[0][0]
        extra = [Decimal(d[k]) for k in ("allowances", "bonus", "deductions")]
        net = basic + extra[0] + extra[1] - extra[2]
        if net < 0:
            raise ValueError("Deductions exceed earnings.")
        db.transaction([("INSERT INTO payroll(employee_id,pay_month,basic,allowances,bonus,deductions,net) VALUES(%s,%s,%s,%s,%s,%s,%s)",
            (emp, d["pay_month"], basic, *extra, net)), ("INSERT INTO notifications(employee_id,message) VALUES(%s,%s)",
            (emp, f"Salary for {d['pay_month']} has been processed."))])
        page.load()
    dialog(page, "Generate salary", [field("employee_id", "Employee", choices=EMPLOYEES), field("pay_month", "Month (YYYY-MM)"),
        field("allowances", "Allowances", "number"), field("bonus", "Bonus", "number"), field("deductions", "Deductions", "number")], save)

def slip(page):
    rid = page.selected()
    if not rid: return
    row = db.query(SQL + " WHERE p.id=%s", (rid,))[0][1:]
    path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
    if path:
        company = db.query("SELECT company FROM settings WHERE id=1")[0][0]
        reports.to_pdf(path, f"{company} - Salary Slip", ["Item", "Value (amounts in Rs.)"], list(zip(HEADINGS, row)))
        messagebox.showinfo("Saved", "Salary slip saved.")

def page(parent, user):
    where, params = own(user)
    buttons = [("Salary slip PDF", slip)]
    if user["role"] != "Employee":
        buttons.insert(0, ("Generate salary", generate))
    admin = user["role"] == "Admin"
    result = CrudPage(parent, "Payroll", "payroll", [], SQL + where + " ORDER BY p.pay_month DESC", HEADINGS,
                      params=params, readonly=True, buttons=buttons + ([("Delete record", lambda p: p.delete())] if admin else []))
    return result
