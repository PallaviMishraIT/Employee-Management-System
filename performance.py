from utilities import CrudPage, field, own, EMPLOYEES

def page(parent, user):
    where, params = own(user)
    return CrudPage(parent, "Performance History", "reviews", [field("employee_id", "Employee", choices=EMPLOYEES),
        field("review_date", "Review date", "date"), field("rating", "Rating (1-5)", choices=[1, 2, 3, 4, 5]), field("feedback", "Feedback")],
        "SELECT r.id,e.name,r.review_date,r.rating,r.feedback FROM reviews r JOIN employees e ON e.id=r.employee_id" + where,
        ["Employee", "Date", "Rating", "Feedback"], params=params, readonly=user["role"] == "Employee")
