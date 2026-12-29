from utilities import CrudPage, field

def page(parent, user):
    return CrudPage(parent, "Departments", "departments",
        [field("name", "Name"), field("description", "Description", required=False)],
        "SELECT id,name,description FROM departments ORDER BY name", ["Name", "Description"])
