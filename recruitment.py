from tkinter import ttk
from utilities import CrudPage, field

def page(parent, user):
    book = ttk.Notebook(parent)
    book.add(CrudPage(book, "Job Vacancies", "vacancies", [field("title", "Title"),
        field("department_id", "Department", choices="SELECT id,name FROM departments"), field("openings", "Openings", choices=list(range(1, 21))),
        field("status", "Status", choices=["Open", "Closed"])],
        "SELECT v.id,v.title,d.name,v.openings,v.status FROM vacancies v JOIN departments d ON d.id=v.department_id",
        ["Title", "Department", "Openings", "Status"]), text="Vacancies")
    book.add(CrudPage(book, "Candidates and Interviews", "candidates", [field("vacancy_id", "Vacancy", choices="SELECT id,title FROM vacancies"),
        field("name", "Name"), field("email", "Email", "email"), field("phone", "Phone", "phone", False),
        field("interview_date", "Interview date", "date", False), field("interviewer", "Interviewer", required=False),
        field("status", "Status", choices=["Applied", "Interview", "Selected", "Rejected"])],
        "SELECT c.id,c.name,v.title,c.email,c.phone,c.interview_date,c.interviewer,c.status FROM candidates c JOIN vacancies v ON v.id=c.vacancy_id",
        ["Name", "Vacancy", "Email", "Phone", "Interview", "Interviewer", "Status"]), text="Candidates")
    return book
