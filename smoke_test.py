"""Opens every screen for every role against a throwaway database."""
import os, tempfile
os.environ["EMS_DATA_DIR"] = tempfile.mkdtemp()
from tkinter import ttk
import auth, database as db, main

db.init()
auth.create_admin("admin", "password123")
db.run("INSERT INTO departments(name) VALUES('IT')")
db.run("INSERT INTO designations(title) VALUES('Developer')")
db.run("INSERT INTO employees(code,name,email,department_id,designation_id,join_date,salary) "
       "VALUES('E1','Test','t@example.com',1,1,'2026-01-01','50000')")
app = main.App()
app.withdraw()
for role in ("Admin", "HR Manager", "Employee"):
    user = dict(id=1, name="admin", role=role, employee_id=1)
    for text, builder, roles in main.MENU:
        if role in roles:
            frame = ttk.Frame(app)
            builder(frame, user).pack()
            app.update()
            frame.destroy()
            print("ok", role, builder.__module__, builder.__name__)
app.destroy()
