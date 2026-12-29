import os, tempfile, tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import database as db
from utilities import CrudPage, dialog, field, own, linked, EMPLOYEES

ALLOWED = (".pdf", ".png", ".jpg", ".jpeg", ".docx", ".xlsx", ".txt")

def upload(page, user):
    def store(emp):
        path = filedialog.askopenfilename(filetypes=[("Documents", " ".join("*" + e for e in ALLOWED))])
        if not path: return
        if not path.lower().endswith(ALLOWED) or os.path.getsize(path) > 10_000_000:
            raise ValueError("Choose a PDF, image, Word, Excel or text file under 10 MB.")
        with open(path, "rb") as f:
            db.run("INSERT INTO documents(employee_id,name,content) VALUES(%s,%s,%s)", (emp, os.path.basename(path), f.read()))
        page.load()
    if user["role"] == "Employee":
        store(linked(user))
    else:
        dialog(page, "Upload for", [field("e", "Employee", choices=EMPLOYEES)], lambda d: store(d["e"]))

def fetch(page):
    rid = page.selected()
    return db.query("SELECT name,content FROM documents WHERE id=%s", (rid,))[0] if rid else None

def write(path, content):
    with open(path, "wb") as f:
        f.write(content)

def view(page):
    doc = fetch(page)
    if not doc: return
    name, content = doc
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED:
        raise ValueError("This file type cannot be opened.")
    path = os.path.join(tempfile.mkdtemp(), os.path.basename(name))
    write(path, content)
    if ext in (".png", ".jpg", ".jpeg"):
        image = Image.open(path); image.thumbnail((800, 600))
        win = tk.Toplevel(page); win.title(name)
        label = tk.Label(win); label.image = ImageTk.PhotoImage(image)
        label.configure(image=label.image); label.pack()
    else:
        os.startfile(path)

def download(page):
    doc = fetch(page)
    if not doc: return
    path = filedialog.asksaveasfilename(initialfile=doc[0])
    if path:
        write(path, doc[1]); messagebox.showinfo("Saved", "Document downloaded.")

def page(parent, user):
    where, params = own(user)
    return CrudPage(parent, "Documents", "documents", [], "SELECT x.id,e.name,x.name FROM documents x JOIN employees e ON e.id=x.employee_id" + where,
        ["Employee", "File"], params=params, readonly=True,
        buttons=[("Upload", lambda p: upload(p, user)), ("View", view), ("Download", download), ("Delete", lambda p: p.delete())])
