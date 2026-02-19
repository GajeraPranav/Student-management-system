import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import sqlite3

# ================= DATABASE SETUP =================
conn = sqlite3.connect("students.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    sid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    course TEXT NOT NULL,
    semester TEXT NOT NULL,
    specialization TEXT,
    present_days INTEGER DEFAULT 0,
    total_days INTEGER DEFAULT 0,
    marks INTEGER,
    fees_paid INTEGER DEFAULT 0,
    total_fees INTEGER DEFAULT 50000
)
""")
conn.commit()


# ================= STUDENT CLASS =================
# ================= STUDENT CLASS =================
class Student:

    def __init__(self, sid, name, course, semester):
        self.sid = sid
        self.name = name
        self.course = course
        self.semester = semester
        self.specialization = None
        self.present_days = 0
        self.total_days = 0
        self.marks = None
        self.fees_paid = 0
        self.total_fees = 50000

    def calculate_grade(self):
        if self.marks is None:
            return "N/A"
        elif self.marks >= 90:
            return "A+"
        elif self.marks >= 75:
            return "A"
        elif self.marks >= 60:
            return "B"
        elif self.marks >= 40:
            return "C"
        else:
            return "Fail"

    def attendance_percentage(self):
        if self.total_days == 0:
            return 0
        return round((self.present_days / self.total_days) * 100, 2)

    def fees_due(self):
        return self.total_fees - self.fees_paid

# ================= SESSION INIT =================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = None


# ================= LOGIN PAGE =================
def login_page():

    st.title("🔐 Smart Student Management Login")

    users = {
        "admin": "admin123",
        "teacher": "teach123",
        "account": "acc123"
    }

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

        if submit:
            if username in users and users[username] == password:
                st.session_state.logged_in = True
                st.session_state.role = username
                st.rerun()
            else:
                st.error("Invalid Username or Password")


# ================= LOAD STUDENTS =================
def load_students():

    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()

    students = {}

    for row in rows:
        s = Student(row[0], row[1], row[2], row[3])
        s.specialization = row[4]
        s.present_days = row[5]
        s.total_days = row[6]
        s.marks = row[7]
        s.fees_paid = row[8]
        s.total_fees = row[9]
        students[row[0]] = s

    return students


# ================= MAIN APP =================
def main_app():

    role = st.session_state.role
    students = load_students()

    st.sidebar.title(f"Welcome, {role.upper()}")

    menu = [
        "Add Student",
        "View Students",
        "Mark Attendance",
        "Add Marks",
        "Add Fees",
        "Delete Student",
        "Result Summary",
        "Show Topper",
        "Show Fee Defaulters",
        "Visual Analytics"
    ]

    choice = st.sidebar.selectbox("Navigation", menu)

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.rerun()

    st.header(f"📌 {choice}")

    # ================= ADD STUDENT =================
    if choice == "Add Student":

        if role == "admin":

            with st.form("add_form"):

                sid = st.text_input("Student ID")
                name = st.text_input("Name")
                course = st.text_input("Course")
                semester = st.selectbox("Semester", [f"Sem-{i}" for i in range(1, 9)])

                specialization = None
                if semester == "Sem-6":
                    specialization = st.selectbox(
                        "Specialization",
                        [
                            "Artificial Intelligence",
                            "Data Science",
                            "Cyber Security",
                            "Cloud Computing",
                            "Software Development"
                        ]
                    )

                submitted = st.form_submit_button("Register Student")

                if submitted:
                    if not sid or not name or not course:
                        st.warning("Please fill all required fields.")
                    else:
                        try:
                            cursor.execute("""
                                INSERT INTO students
                                VALUES (?, ?, ?, ?, ?, 0, 0, NULL, 0, 50000)
                            """, (sid, name, course, semester, specialization))
                            conn.commit()
                            st.success("Student Added Successfully!")
                            st.rerun()
                        except sqlite3.IntegrityError:
                            st.error("Student ID already exists!")

        else:
            st.warning("Admin Access Only")

    # ================= VIEW STUDENTS =================
    elif choice == "View Students":

        if students:

            data = []

            for s in students.values():
                data.append([
                    s.sid,
                    s.name,
                    s.course,
                    s.semester,
                    s.specialization,
                    s.marks,
                    s.calculate_grade(),
                    f"{s.attendance_percentage()}%",
                    s.fees_paid,
                    s.fees_due()
                ])

            df = pd.DataFrame(data, columns=[
                "ID", "Name", "Course", "Semester",
                "Specialization", "Marks", "Grade",
                "Attendance", "Paid", "Due"
            ])

            st.dataframe(df, use_container_width=True)

        else:
            st.info("No Students Found")

    # ================= MARK ATTENDANCE =================
    elif choice == "Mark Attendance":

        if role in ["admin", "teacher"] and students:

            sid = st.selectbox("Select Student", list(students.keys()))
            status = st.radio("Status", ["Present", "Absent"])

            if st.button("Update Attendance"):

                if status == "Present":
                    cursor.execute("""
                        UPDATE students
                        SET present_days = present_days + 1,
                            total_days = total_days + 1
                        WHERE sid = ?
                    """, (sid,))
                else:
                    cursor.execute("""
                        UPDATE students
                        SET total_days = total_days + 1
                        WHERE sid = ?
                    """, (sid,))

                conn.commit()
                st.success("Attendance Updated!")
                st.rerun()

    # ================= ADD MARKS =================
    elif choice == "Add Marks":

        if role in ["admin", "teacher"] and students:

            sid = st.selectbox("Select Student", list(students.keys()))
            marks = st.number_input("Enter Marks", 0, 100)

            if st.button("Submit"):
                cursor.execute("UPDATE students SET marks = ? WHERE sid = ?", (marks, sid))
                conn.commit()
                st.success("Marks Updated")
                st.rerun()

    # ================= ADD FEES =================
    elif choice == "Add Fees":

        if role in ["admin", "account"] and students:

            sid = st.selectbox("Select Student", list(students.keys()))
            amount = st.number_input("Amount Paid", min_value=0)

            if st.button("Process Payment"):
                cursor.execute("""
                    UPDATE students
                    SET fees_paid = fees_paid + ?
                    WHERE sid = ?
                """, (amount, sid))
                conn.commit()
                st.success("Fees Updated")
                st.rerun()

    # ================= DELETE STUDENT =================
    elif choice == "Delete Student":

        if role == "admin" and students:

            sid = st.selectbox("Select Student", list(students.keys()))

            if st.button("Delete"):
                cursor.execute("DELETE FROM students WHERE sid = ?", (sid,))
                conn.commit()
                st.success("Deleted Successfully")
                st.rerun()

    # ================= RESULT SUMMARY =================
    elif choice == "Result Summary":

        marks = [s.marks for s in students.values() if s.marks is not None]

        if marks:
            st.metric("Average", round(sum(marks) / len(marks), 2))
            st.metric("Highest", max(marks))
            st.metric("Lowest", min(marks))
        else:
            st.info("No Marks Data")

    # ================= SHOW TOPPER =================
    elif choice == "Show Topper":

        valid = [s for s in students.values() if s.marks is not None]

        if valid:
            topper = max(valid, key=lambda x: x.marks)
            st.success(f"🏆 Topper: {topper.name} ({topper.marks} marks)")
        else:
            st.info("No Marks Data")

    # ================= FEE DEFAULTERS =================
    elif choice == "Show Fee Defaulters":

        defaulters = [
            [s.sid, s.name, s.fees_due()]
            for s in students.values()
            if s.fees_due() > 0
        ]

        if defaulters:
            df = pd.DataFrame(defaulters, columns=["ID", "Name", "Due"])
            st.table(df)
        else:
            st.success("No Defaulters")

    # ================= VISUAL ANALYTICS =================
    elif choice == "Visual Analytics":

        if students:

            chart = st.selectbox("Select Chart", ["Marks", "Fees"])

            names = [s.name for s in students.values()]
            fig, ax = plt.subplots()

            if chart == "Marks":
                values = [s.marks if s.marks else 0 for s in students.values()]
                ax.bar(names, values)
                ax.set_title("Marks Distribution")
            else:
                values = [s.fees_paid for s in students.values()]
                ax.bar(names, values)
                ax.set_title("Fees Collection")

            plt.xticks(rotation=45)
            st.pyplot(fig)

        else:
            st.warning("No Data Available")


# ================= RUN APP =================
if not st.session_state.logged_in:
    login_page()
else:
    main_app()
