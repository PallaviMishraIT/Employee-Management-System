from datetime import date
from tkinter import messagebox
import database as db
from utilities import CrudPage, dialog, field, own, linked

def balance(emp):
    quota = db.query("SELECT leave_days FROM settings WHERE id=1")[0][0]
    used = db.query("SELECT COALESCE(SUM(DATEDIFF(end_date,start_date)+1),0) FROM leaves WHERE employee_id=%s "
                    "AND status='Approved' AND YEAR(start_date)=YEAR(CURDATE())", (emp,))[0][0]
    return quota - int(used)

def apply(page, user):
    emp = linked(user)
    def save(d):
        start, end = date.fromisoformat(d["start_date"]), date.fromisoformat(d["end_date"])
        if end < start or start.year != date.today().year or end.year != start.year:
            raise ValueError("Use dates in the current year, with end on or after start.")
        if (end - start).days + 1 > balance(emp):
            raise ValueError("Not enough leave balance.")
        if db.query("SELECT id FROM leaves WHERE employee_id=%s AND status<>'Rejected' AND start_date<=%s AND end_date>=%s", (emp, end, start)):
            raise ValueError("These dates overlap an existing request.")
        db.run("INSERT INTO leaves(employee_id,leave_type,start_date,end_date,reason) VALUES(%s,%s,%s,%s,%s)",
               (emp, d["leave_type"], start, end, d["reason"]))
        page.load()
    dialog(page, "Apply for leave", [field("leave_type", "Type", choices=["Casual", "Sick", "Earned"]),
        field("start_date", "From", "date"), field("end_date", "To", "date"), field("reason", "Reason")], save)

def decide(page, user, status):
    rid = page.selected()
    if not rid: return
    emp, state, days = db.query("SELECT employee_id,status,DATEDIFF(end_date,start_date)+1 FROM leaves WHERE id=%s", (rid,))[0]
    if state != "Pending":
        raise ValueError("Only pending requests can be decided.")
    if emp == user["employee_id"] and user["role"] != "Admin":
        raise ValueError("You cannot decide your own leave.")
    if status == "Approved" and days > balance(emp):
        raise ValueError("Not enough leave balance.")
    db.transaction([("UPDATE leaves SET status=%s WHERE id=%s AND status='Pending'", (status, rid)),
        ("INSERT INTO notifications(employee_id,message) VALUES(%s,%s)", (emp, f"Your leave request was {status.lower()}."))])
    page.load()

def page(parent, user):
    where, params = own(user)
    buttons = [("Apply", lambda p: apply(p, user)),
               ("My balance", lambda p: messagebox.showinfo("Balance", f"{balance(linked(user))} days left this year"))]
    if user["role"] != "Employee":
        buttons += [("Approve", lambda p: decide(p, user, "Approved")), ("Reject", lambda p: decide(p, user, "Rejected"))]
    return CrudPage(parent, "Leave Requests and History", None, [], "SELECT l.id,e.name,l.leave_type,l.start_date,l.end_date,l.reason,l.status "
        "FROM leaves l JOIN employees e ON e.id=l.employee_id" + where + " ORDER BY l.start_date DESC",
        ["Employee", "Type", "From", "To", "Reason", "Status"], params=params, readonly=True, buttons=buttons)
