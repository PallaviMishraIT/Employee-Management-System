from utilities import CrudPage, field

def page(parent, user):
    return CrudPage(parent, "Designations", "designations",
        [field("title", "Job title"), field("description", "Description", required=False)],
        "SELECT id,title,description FROM designations ORDER BY title", ["Title", "Description"])
