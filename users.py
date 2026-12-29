from utilities import CrudPage, field

def page(parent, user):
    def guard(rid, data):
        if rid == user["id"] and (data is None or data["role"] != "Admin" or data["active"] != "Yes"):
            raise ValueError("You cannot delete, demote or disable your own account.")
    return CrudPage(parent, "User Accounts", "users", [
        field("username", "Username"), field("password_hash", "Password", "password"),
        field("role", "Role", choices=["Admin", "HR Manager", "Employee"]),
        field("employee_id", "Linked employee", required=False,
              choices="SELECT id,CONCAT(code,' - ',name) FROM employees ORDER BY code"),
        field("active", "Active", choices=["Yes", "No"])],
        "SELECT u.id,u.username,u.role,e.name,u.active FROM users u LEFT JOIN employees e ON e.id=u.employee_id",
        ["Username", "Role", "Employee", "Active"], guard)
