import database as db
from utilities import CrudPage, own, linked

def check_in(page, user):
    db.run("INSERT INTO attendance(employee_id,work_date,check_in) VALUES(%s,CURDATE(),NOW())", (linked(user),))
    page.load()

def check_out(page, user):
    rows = db.query("SELECT id FROM attendance WHERE employee_id=%s AND work_date=CURDATE() AND check_out IS NULL", (linked(user),))
    if not rows:
        raise ValueError("No open check-in for today.")
    db.run("UPDATE attendance SET check_out=NOW() WHERE id=%s", (rows[0][0],))
    page.load()

def page(parent, user):
    where, params = own(user)
    return CrudPage(parent, "Attendance", None, [], "SELECT a.id,e.name,a.work_date,a.check_in,a.check_out,"
        "ROUND((julianday(a.check_out)-julianday(a.check_in))*24,2) FROM attendance a JOIN employees e ON e.id=a.employee_id"
        + where + " ORDER BY a.work_date DESC", ["Employee", "Date", "Check in", "Check out", "Hours"], params=params, readonly=True,
        buttons=[("Check in", lambda p: check_in(p, user)), ("Check out", lambda p: check_out(p, user))])
