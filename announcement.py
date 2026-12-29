from utilities import CrudPage, field

def page(parent, user):
    return CrudPage(parent, "Announcements", "announcements", [field("title", "Title"), field("message", "Message")],
        "SELECT id,title,message,posted FROM announcements ORDER BY posted DESC", ["Title", "Message", "Posted"],
        readonly=user["role"] == "Employee")
