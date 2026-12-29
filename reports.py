from tkinter import ttk, filedialog, messagebox
from xml.sax.saxutils import escape
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, Paragraph, Spacer
from utilities import CrudPage

def to_pdf(path, title, headings, rows):
    styles = getSampleStyleSheet()
    cell = lambda v: Paragraph(escape(str(v)), styles["BodyText"])
    table = Table([[cell(v) for v in r] for r in [headings, *rows]], repeatRows=1)
    table.setStyle([("GRID", (0, 0), (-1, -1), .5, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.lightsteelblue)])
    SimpleDocTemplate(path, pagesize=landscape(A4)).build([Paragraph(escape(title), styles["Title"]), Spacer(1, 12), table])

def to_excel(path, headings, rows):
    book = Workbook()
    for r, row in enumerate([headings, *rows], 1):
        for c, value in enumerate(row, 1):
            item = book.active.cell(r, c, value)
            if isinstance(value, str): item.data_type = "s"   # never run as a formula
    book.save(path)

REPORTS = {
 "Employee": ("SELECT e.id,e.code,e.name,d.name,e.join_date,e.status FROM employees e JOIN departments d ON d.id=e.department_id",
              ["Code", "Name", "Department", "Joined", "Status"]),
 "Attendance": ("SELECT a.id,e.name,a.work_date,a.check_in,a.check_out FROM attendance a JOIN employees e ON e.id=a.employee_id",
                ["Employee", "Date", "Check in", "Check out"]),
 "Leave": ("SELECT l.id,e.name,l.leave_type,l.start_date,l.end_date,l.status FROM leaves l JOIN employees e ON e.id=l.employee_id",
           ["Employee", "Type", "From", "To", "Status"]),
 "Payroll": ("SELECT p.id,e.name,p.pay_month,p.basic,p.net FROM payroll p JOIN employees e ON e.id=p.employee_id",
             ["Employee", "Month", "Basic", "Net"])}

def export(page, name, headings, kind):
    path = filedialog.asksaveasfilename(defaultextension=kind, filetypes=[(kind, "*" + kind)])
    if not path: return
    if kind == ".pdf": to_pdf(path, f"{name} Report", headings, page.visible)
    else: to_excel(path, headings, page.visible)
    messagebox.showinfo("Saved", "Report exported (current search results).")

def page(parent, user):
    book = ttk.Notebook(parent)
    for name, (sql, headings) in REPORTS.items():
        buttons = [(label, lambda p, n=name, h=headings, k=kind: export(p, n, h, k))
                   for label, kind in (("Export PDF", ".pdf"), ("Export Excel", ".xlsx"))]
        book.add(CrudPage(book, f"{name} Report", None, [], sql, headings, readonly=True, buttons=buttons), text=name)
    return book
