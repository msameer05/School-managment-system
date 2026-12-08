import json
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd
import streamlit as st

# ------------------------------------------------------------------ #
# Page setup
# ------------------------------------------------------------------ #
st.set_page_config(
    page_title="EduManage | School Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    #MainMenu, footer {visibility: hidden;}
    .block-container {padding-top: 2rem; padding-bottom: 2rem; max-width: 1200px;}

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e1b4b 0%, #312e81 100%);
    }
    section[data-testid="stSidebar"] * {color: #e0e7ff !important;}
    section[data-testid="stSidebar"] hr {border-color: rgba(255,255,255,.15);}

    /* Hero header */
    .hero {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        padding: 1.6rem 2rem; border-radius: 16px; color: white;
        margin-bottom: 1.5rem; box-shadow: 0 10px 30px rgba(79,70,229,.25);
    }
    .hero h1 {margin: 0; font-size: 1.9rem; color: white;}
    .hero p {margin: .3rem 0 0; opacity: .9;}

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e5e7eb; border-radius: 14px;
        padding: 1rem 1.2rem; box-shadow: 0 2px 10px rgba(0,0,0,.04);
    }
    div[data-testid="stMetric"] label {color: #6b7280 !important; font-weight: 600;}
    div[data-testid="stMetricValue"] {color: #4338ca;}

    /* Forms */
    div[data-testid="stForm"] {
        background: white; border: 1px solid #e5e7eb; border-radius: 16px;
        padding: 1.5rem; box-shadow: 0 2px 12px rgba(0,0,0,.04);
    }
    .stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #4f46e5, #7c3aed); color: white;
        border: 0; border-radius: 10px; padding: .55rem 1.4rem; font-weight: 600;
    }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        filter: brightness(1.1); color: white;
    }

    /* Profile card */
    .profile {
        background: white; border: 1px solid #e5e7eb; border-radius: 16px;
        padding: 1.2rem 1.5rem; box-shadow: 0 2px 10px rgba(0,0,0,.04);
    }
    .profile h3 {margin: 0 0 .2rem; color: #1e1b4b;}
    .badge {
        display: inline-block; padding: .15rem .7rem; border-radius: 999px;
        background: #eef2ff; color: #4338ca; font-size: .8rem; font-weight: 600;
        margin-right: .4rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ #
# Data layer (same JSON file as the console version)
# ------------------------------------------------------------------ #
DATABASE = "school_data.json"


def load_data() -> dict:
    data = {"Students": [], "Teachers": []}
    path = Path(DATABASE)
    if path.exists():
        content = path.read_text()
        if content.strip():
            data = json.loads(content)
    data.setdefault("Students", [])
    data.setdefault("Teachers", [])
    return data


def save(data: dict) -> None:
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


# ------------------------------------------------------------------ #
# Domain classes
# ------------------------------------------------------------------ #
class Person(ABC):
    @abstractmethod
    def get_role(self) -> str: ...

    @abstractmethod
    def register(self, data: dict, **fields) -> tuple[bool, str]: ...

    @staticmethod
    def validate_email(email: str) -> bool:
        return "@" in email and "." in email.split("@")[-1]


class Student(Person):
    def get_role(self) -> str:
        return "Student"

    def register(self, data, name, age, email, roll_no):
        if not all([name.strip(), email.strip(), roll_no.strip()]):
            return False, "Please fill in all fields."
        if not self.validate_email(email):
            return False, "Invalid email format."
        if any(s["Roll_no"] == roll_no for s in data["Students"]):
            return False, "Roll number already exists."
        data["Students"].append(
            {"name": name.strip(), "age": int(age), "email": email.strip(),
             "Roll_no": roll_no.strip(), "Grades": {}}
        )
        save(data)
        return True, f"Student {name} registered successfully."

    def add_grade(self, data, roll_no, subject, marks):
        if not subject.strip():
            return False, "Please enter a subject."
        for s in data["Students"]:
            if s["Roll_no"] == roll_no:
                s["Grades"][subject.strip()] = float(marks)
                save(data)
                return True, f"Grade saved for {s['name']} in {subject}."
        return False, "Student not found."

    @staticmethod
    def average(student: dict) -> float:
        g = student.get("Grades", {})
        return sum(g.values()) / len(g) if g else 0.0


class Teacher(Person):
    def get_role(self) -> str:
        return "Teacher"

    def register(self, data, name, age, email, subject, emp_id):
        if not all([name.strip(), email.strip(), subject.strip(), emp_id.strip()]):
            return False, "Please fill in all fields."
        if not self.validate_email(email):
            return False, "Invalid email format."
        if any(t["Emp_id"] == emp_id for t in data["Teachers"]):
            return False, "Employee ID already exists."
        data["Teachers"].append(
            {"name": name.strip(), "age": int(age), "email": email.strip(),
             "Subject": subject.strip(), "Emp_id": emp_id.strip()}
        )
        save(data)
        return True, f"Teacher {name} registered successfully."


student_svc = Student()
teacher_svc = Teacher()


# ------------------------------------------------------------------ #
# UI helpers
# ------------------------------------------------------------------ #
def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def feedback(ok: bool, msg: str) -> None:
    if ok:
        st.toast(msg, icon="✅")
        st.success(msg)
    else:
        st.error(msg)


# ------------------------------------------------------------------ #
# Pages
# ------------------------------------------------------------------ #
def page_dashboard(data):
    hero("Dashboard", "A quick overview of your school at a glance.")
    students, teachers = data["Students"], data["Teachers"]
    avgs = [Student.average(s) for s in students if s["Grades"]]
    subjects = {t["Subject"] for t in teachers}

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Students", len(students))
    c2.metric("Teachers", len(teachers))
    c3.metric("Subjects Taught", len(subjects))
    c4.metric("Avg. Score", f"{sum(avgs) / len(avgs):.1f}" if avgs else "—")

    st.write("")
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Student performance")
        if avgs:
            df = pd.DataFrame(
                {"Student": [s["name"] for s in students if s["Grades"]],
                 "Average": avgs}
            ).set_index("Student")
            st.bar_chart(df, color="#6366f1")
        else:
            st.info("No grades recorded yet. Add grades to see performance.")
    with right:
        st.subheader("Recently registered")
        if students or teachers:
            recent = [("🎓", s["name"], "Student") for s in students[-3:]] + \
                     [("👩‍🏫", t["name"], "Teacher") for t in teachers[-3:]]
            for icon, name, role in reversed(recent):
                st.markdown(f"{icon} **{name}** <span class='badge'>{role}</span>",
                            unsafe_allow_html=True)
        else:
            st.info("Nobody registered yet.")


def page_register_student(data):
    hero("Register Student", "Add a new student to the school database.")
    with st.form("student_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name", placeholder="e.g. Ayesha Khan")
        roll_no = c2.text_input("Roll number", placeholder="e.g. 2026-001")
        email = c1.text_input("Email", placeholder="name@example.com")
        age = c2.number_input("Age", min_value=3, max_value=100, value=15)
        submitted = st.form_submit_button("Register student")
    if submitted:
        feedback(*student_svc.register(data, name, age, email, roll_no))


def page_register_teacher(data):
    hero("Register Teacher", "Add a new faculty member to the school database.")
    with st.form("teacher_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name", placeholder="e.g. Mr. Ahmed")
        emp_id = c2.text_input("Employee ID", placeholder="e.g. EMP-101")
        email = c1.text_input("Email", placeholder="name@example.com")
        subject = c2.text_input("Subject", placeholder="e.g. Mathematics")
        age = c1.number_input("Age", min_value=18, max_value=100, value=30)
        submitted = st.form_submit_button("Register teacher")
    if submitted:
        feedback(*teacher_svc.register(data, name, age, email, subject, emp_id))


def page_grades(data):
    hero("Manage Grades", "Record or update a student's marks by subject.")
    students = data["Students"]
    if not students:
        st.info("Register a student first.")
        return

    options = {f'{s["name"]}  ·  {s["Roll_no"]}': s["Roll_no"] for s in students}
    choice = st.selectbox("Select student", list(options))
    roll_no = options[choice]

    with st.form("grade_form", clear_on_submit=True):
        c1, c2 = st.columns([2, 1])
        subject = c1.text_input("Subject", placeholder="e.g. Physics")
        marks = c2.number_input("Marks", min_value=0.0, max_value=100.0,
                                value=50.0, step=0.5)
        submitted = st.form_submit_button("Save grade")
    if submitted:
        feedback(*student_svc.add_grade(data, roll_no, subject, marks))
        data = load_data()

    current = next(s for s in data["Students"] if s["Roll_no"] == roll_no)
    if current["Grades"]:
        st.subheader("Current grades")
        df = pd.DataFrame(current["Grades"].items(), columns=["Subject", "Marks"])
        c1, c2 = st.columns([1, 1])
        c1.dataframe(df, hide_index=True, use_container_width=True)
        c2.bar_chart(df.set_index("Subject"), color="#7c3aed")


def page_students(data):
    hero("Student Directory", "Search students and view detailed profiles.")
    students = data["Students"]
    if not students:
        st.info("No students registered yet.")
        return

    query = st.text_input("🔍 Search by name or roll number")
    filtered = [s for s in students
                if query.lower() in s["name"].lower()
                or query.lower() in s["Roll_no"].lower()]

    df = pd.DataFrame(
        [{"Name": s["name"], "Roll No": s["Roll_no"], "Age": s["age"],
          "Email": s["email"], "Subjects": len(s["Grades"]),
          "Average": round(Student.average(s), 1)} for s in filtered]
    )
    st.dataframe(
        df, hide_index=True, use_container_width=True,
        column_config={"Average": st.column_config.ProgressColumn(
            "Average", min_value=0, max_value=100, format="%.1f")},
    )

    if filtered:
        st.subheader("Student profile")
        pick = st.selectbox("View details", [s["Roll_no"] for s in filtered],
                            format_func=lambda r: next(
                                f'{s["name"]} ({r})' for s in filtered
                                if s["Roll_no"] == r))
        s = next(x for x in filtered if x["Roll_no"] == pick)
        st.markdown(
            f"""<div class="profile"><h3>{s['name']}</h3>
            <span class="badge">Roll {s['Roll_no']}</span>
            <span class="badge">Age {s['age']}</span>
            <p style="margin:.6rem 0 0;color:#6b7280">✉️ {s['email']}</p></div>""",
            unsafe_allow_html=True,
        )
        st.write("")
        c1, c2 = st.columns(2)
        c1.metric("Average", f"{Student.average(s):.1f}")
        c2.metric("Subjects", len(s["Grades"]))
        if s["Grades"]:
            st.bar_chart(pd.Series(s["Grades"], name="Marks"), color="#6366f1")


def page_teachers(data):
    hero("Teacher Directory", "Browse all faculty members.")
    teachers = data["Teachers"]
    if not teachers:
        st.info("No teachers registered yet.")
        return

    query = st.text_input("🔍 Search by name, subject or employee ID")
    q = query.lower()
    filtered = [t for t in teachers
                if q in t["name"].lower() or q in t["Subject"].lower()
                or q in t["Emp_id"].lower()]
    df = pd.DataFrame(
        [{"Name": t["name"], "Employee ID": t["Emp_id"], "Subject": t["Subject"],
          "Age": t["age"], "Email": t["email"]} for t in filtered]
    )
    st.dataframe(df, hide_index=True, use_container_width=True)


# ------------------------------------------------------------------ #
# Navigation
# ------------------------------------------------------------------ #
PAGES = {
    "📊  Dashboard": page_dashboard,
    "➕  Register Student": page_register_student,
    "👩‍🏫  Register Teacher": page_register_teacher,
    "📝  Manage Grades": page_grades,
    "🎓  Student Directory": page_students,
    "🏫  Teacher Directory": page_teachers,
}

with st.sidebar:
    st.markdown("## 🎓 EduManage")
    st.caption("School Management System")
    st.divider()
    selection = st.radio("Navigation", list(PAGES), label_visibility="collapsed")
    st.divider()
    st.caption("Data stored in `school_data.json`")

PAGES[selection](load_data())