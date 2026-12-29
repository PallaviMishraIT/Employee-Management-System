from tkinter import ttk
import database as db
from utilities import CrudPage, field

def page(parent, user):
    return CrudPage(parent, "Company and Application Settings", "settings",
        [field("company", "Company name"), field("address", "Address", required=False), field("leave_days", "Annual leave days", "number")],
        "SELECT id,company,address,leave_days FROM settings", ["Company", "Address", "Leave days"],
        readonly=True, buttons=[("Edit settings", lambda p: p.edit())])
