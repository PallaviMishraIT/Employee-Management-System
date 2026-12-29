from utilities import CrudPage

def page(parent, user):
    return CrudPage(parent, "Notifications", None, [],
        "SELECT CONCAT(1,id),message,created FROM notifications WHERE employee_id=%s UNION ALL "
        "SELECT CONCAT(2,id),CONCAT('Announcement: ',title),posted FROM announcements ORDER BY 3 DESC",
        ["Message", "Date"], params=(user["employee_id"],), readonly=True)
