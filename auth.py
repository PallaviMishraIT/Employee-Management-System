import hashlib, hmac, os
from tkinter import messagebox, simpledialog
import database as db

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def verify(password, stored):
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)

def login(username, password):
    rows = db.query("SELECT id,username,password_hash,role,employee_id FROM users WHERE username=%s AND active='Yes'", (username,))
    if rows and verify(password, rows[0][2]):
        uid, name, _, role, emp = rows[0]
        return dict(id=uid, name=name, role=role, employee_id=emp)
    return None

def needs_admin():
    return db.query("SELECT COUNT(*) FROM users")[0][0] == 0

def create_admin(username, password):
    if not username or len(password) < 8:
        raise ValueError("Enter a username and a password of at least 8 characters.")
    if not needs_admin():
        raise ValueError("An account already exists.")
    db.run("INSERT INTO users(username,password_hash,role) VALUES(%s,%s,'Admin')", (username, hash_password(password)))

def change_password(parent, user):
    ask = lambda text: simpledialog.askstring("Change password", text, show="*", parent=parent)
    old = ask("Current password:")
    if old is None: return
    stored = db.query("SELECT password_hash FROM users WHERE id=%s", (user["id"],))[0][0]
    if not verify(old, stored):
        return messagebox.showerror("Error", "Current password is incorrect.")
    new = ask("New password (8+ characters):")
    if new is None: return
    if len(new) < 8 or new != ask("Confirm new password:"):
        return messagebox.showerror("Error", "Passwords must match and have 8+ characters.")
    db.run("UPDATE users SET password_hash=%s WHERE id=%s", (hash_password(new), user["id"]))
    messagebox.showinfo("Done", "Password changed.")
