from flask import Flask, render_template, request, redirect, session, flash, send_file
from config import SECRET_KEY
from database.db import get_connection
from datetime import date, timedelta
from utils.face_capture import capture_face
from utils.face_encoding import create_encoding
from utils.face_recognition_engine import start_recognition
from openpyxl import Workbook
from flask import send_file
import os
import csv
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
import smtplib
from email.message import EmailMessage
from config import EMAIL_ADDRESS, EMAIL_PASSWORD
from openpyxl import load_workbook


app = Flask(__name__)
app.secret_key = SECRET_KEY

# ---------------- LOGIN ----------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        )

        admin = cursor.fetchone()

        conn.close()

        if admin:
            session["admin"] = username
            return redirect("/dashboard")

        flash("Invalid username or password!", "danger")
        return redirect("/")


    return render_template("login.html")



# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    # -----------------------------
    # Statistics
    # -----------------------------

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    today = date.today().isoformat()

    present_today = conn.execute(
        """
        SELECT COUNT(DISTINCT student_id)
        FROM attendance
        WHERE date=?
        """,
        (today,)
    ).fetchone()[0]

    absent_today = total_students - present_today

    attendance_percentage = (
        round((present_today / total_students) * 100, 1)
        if total_students else 0
    )

    # -----------------------------
    # Last 7 Days Attendance
    # -----------------------------

    chart_labels = []
    chart_values = []

    for i in range(6, -1, -1):

        day = date.today() - timedelta(days=i)

        day_string = day.isoformat()

        count = conn.execute(
            """
            SELECT COUNT(DISTINCT student_id)
            FROM attendance
            WHERE date=?
            """,
            (day_string,)
        ).fetchone()[0]

        chart_labels.append(day.strftime("%d %b"))
        chart_values.append(count)

    # -----------------------------
    # Department Statistics
    # -----------------------------

    departments = conn.execute("""
    SELECT department, COUNT(*)
    FROM students
    GROUP BY department
    """).fetchall()

    dept_labels = [row[0] for row in departments]
    dept_values = [row[1] for row in departments]

    # -----------------------------
    # Recent Attendance
    # -----------------------------

    recent = conn.execute(
        """
        SELECT
            students.name,
            students.roll_no,
            attendance.time,
            attendance.date
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        ORDER BY attendance.id DESC
        LIMIT 10
        """
    ).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",

        total_students=total_students,
        present_today=present_today,
        absent_today=absent_today,
        attendance_percentage=attendance_percentage,

        chart_labels=chart_labels,
        chart_values=chart_values,

        dept_labels=dept_labels,
        dept_values=dept_values,

        recent=recent
    )



# ---------------- REGISTER STUDENT ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if "admin" not in session:
        return redirect("/")


    if request.method == "POST":

        try:

            conn = get_connection()


            conn.execute("""
            INSERT INTO students
            (roll_no,name,course,year,department,email,phone)
            VALUES(?,?,?,?,?,?,?)
            """, (

                request.form["roll_no"],
                request.form["name"],
                request.form["course"],
                request.form["year"],
                request.form["department"],
                request.form["email"],
                request.form["phone"]

            ))


            conn.commit()
            conn.close()


            flash("Student registered successfully!", "success")

            return redirect("/students")


        except Exception:

            flash("Roll number already exists!", "danger")

            return redirect("/register")


    return render_template("register_student.html")



# ---------------- STUDENT LIST + SEARCH ----------------

@app.route("/students")
def students():

    if "admin" not in session:
        return redirect("/")


    search = request.args.get("search", "")


    conn = get_connection()


    if search:

        students = conn.execute("""
        SELECT * FROM students
        WHERE name LIKE ?
        OR roll_no LIKE ?
        OR department LIKE ?
        ORDER BY id DESC
        """, (

            f"%{search}%",
            f"%{search}%",
            f"%{search}%"

        )).fetchall()


    else:

        students = conn.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()


    conn.close()


    return render_template(
        "students.html",
        students=students,
        search=search
    )


@app.route("/capture_face/<int:id>")
def capture_student_face(id):

    if "admin" not in session:
        return redirect("/")

    capture_face(id)

    result = create_encoding(id)

    if result:
        flash("Face registered successfully!", "success")
    else:
        flash("Face encoding failed!", "danger")

    return redirect("/students")


# ---------------- EDIT STUDENT ----------------

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    if "admin" not in session:
        return redirect("/")


    conn = get_connection()


    if request.method == "POST":


        conn.execute("""
        UPDATE students
        SET
        roll_no=?,
        name=?,
        course=?,
        year=?,
        department=?,
        email=?,
        phone=?

        WHERE id=?

        """, (

            request.form["roll_no"],
            request.form["name"],
            request.form["course"],
            request.form["year"],
            request.form["department"],
            request.form["email"],
            request.form["phone"],
            id

        ))


        conn.commit()
        conn.close()


        flash("Student updated successfully!", "success")

        return redirect("/students")



    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()


    conn.close()


    return render_template(
        "edit_student.html",
        student=student
    )



# ---------------- DELETE STUDENT ----------------

@app.route("/delete/<int:id>")
def delete_student(id):

    if "admin" not in session:
        return redirect("/")


    conn = get_connection()


    conn.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )


    conn.commit()
    conn.close()


    flash("Student deleted successfully!", "warning")

    return redirect("/students")



# ---------------- ATTENDANCE ----------------

""" @app.route("/attendance")
def attendance():

    if "admin" not in session:
        return redirect("/")

    return render_template("attendance.html")
 """


# ---------------- REPORTS ----------------

@app.route("/reports")
def reports():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_attendance = conn.execute(
        "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    today = date.today().isoformat()

    today_attendance = conn.execute(
        """
        SELECT COUNT(DISTINCT student_id)
        FROM attendance
        WHERE date=?
        """,
        (today,)
    ).fetchone()[0]

    attendance_percentage = (
        round((today_attendance / total_students) * 100, 1)
        if total_students else 0
    )

    departments = conn.execute(
        """
        SELECT department, COUNT(*)
        FROM students
        GROUP BY department
        """
    ).fetchall()

    dept_labels = [row[0] for row in departments]
    dept_values = [row[1] for row in departments]

    monthly = conn.execute(
        """
        SELECT
            strftime('%m', date) AS month,
            COUNT(*)
        FROM attendance
        GROUP BY month
        ORDER BY month
        """
    ).fetchall()

    month_labels = []
    month_values = []

    months = {
        "01":"Jan","02":"Feb","03":"Mar","04":"Apr",
        "05":"May","06":"Jun","07":"Jul","08":"Aug",
        "09":"Sep","10":"Oct","11":"Nov","12":"Dec"
    }

    for row in monthly:
        month_labels.append(months.get(row[0], row[0]))
        month_values.append(row[1])

    conn.close()

    return render_template(

    "reports.html",

    total_students=total_students,
    total_records=total_attendance,
    today_records=today_attendance,
    attendance_percentage=attendance_percentage,

    dept_labels=dept_labels,
    dept_values=dept_values,

    chart_labels=month_labels,
    chart_values=month_values

)

@app.route("/start_attendance")
def start_attendance():

    if "admin" not in session:
        return redirect("/")


    start_recognition()


    return redirect("/dashboard")


@app.route("/attendance")
def attendance():

    if "admin" not in session:
        return redirect("/")

    search = request.args.get("search", "")
    date_filter = request.args.get("date", "")

    conn = get_connection()

    query = """
    SELECT
        attendance.id,
        students.roll_no,
        students.name,
        students.department,
        attendance.date,
        attendance.time,
        attendance.status
    FROM attendance
    JOIN students
        ON attendance.student_id = students.id
    WHERE 1=1
    """

    params = []

    if search:

        query += """
        AND (
            students.name LIKE ?
            OR students.roll_no LIKE ?
        )
        """

        params.extend([
            f"%{search}%",
            f"%{search}%"
        ])

    if date_filter:

        query += """
        AND attendance.date=?
        """

        params.append(date_filter)

    query += """
    ORDER BY attendance.date DESC,
             attendance.time DESC
    """

    records = conn.execute(
        query,
        params
    ).fetchall()

    total_records = conn.execute(
    "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    today = date.today().isoformat()

    today_records = conn.execute(
        """
        SELECT COUNT(*)
        FROM attendance
        WHERE date=?
        """,
        (today,)
    ).fetchone()[0]

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "attendance.html",
        records=records,
        search=search,
        date_filter=date_filter,
        total_records=total_records,
        today_records=today_records,
        total_students=total_students
        )

@app.route("/export_excel")
def export_excel():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    records = conn.execute("""
    SELECT
        students.roll_no,
        students.name,
        students.department,
        attendance.date,
        attendance.time,
        attendance.status
    FROM attendance
    JOIN students
    ON attendance.student_id = students.id
    ORDER BY attendance.date DESC,
             attendance.time DESC
    """).fetchall()

    conn.close()

    wb = Workbook()

    ws = wb.active

    ws.title = "Attendance"

    ws.append([
        "Roll No",
        "Name",
        "Department",
        "Date",
        "Time",
        "Status"
    ])

    for row in records:
        ws.append(list(row))

    os.makedirs("exports", exist_ok=True)

    filename = "exports/attendance_report.xlsx"

    wb.save(filename)

    return send_file(
        filename,
        as_attachment=True
    )

@app.route("/export_csv")
def export_csv():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    records = conn.execute("""
    SELECT
        students.roll_no,
        students.name,
        students.department,
        attendance.date,
        attendance.time,
        attendance.status
    FROM attendance
    JOIN students
        ON attendance.student_id = students.id
    ORDER BY attendance.date DESC,
             attendance.time DESC
    """).fetchall()

    conn.close()

    os.makedirs("exports", exist_ok=True)

    filename = "exports/attendance_report.csv"

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Roll No",
            "Name",
            "Department",
            "Date",
            "Time",
            "Status"
        ])

        for row in records:
            writer.writerow(list(row))

    return send_file(
        filename,
        as_attachment=True
    )


@app.route("/attendance_percentage")
def attendance_percentage():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    total_days = conn.execute("""
        SELECT COUNT(DISTINCT date)
        FROM attendance
    """).fetchone()[0]

    students = conn.execute("""
        SELECT
            id,
            roll_no,
            name,
            department
        FROM students
        ORDER BY roll_no
    """).fetchall()

    report = []

    for student in students:

        present = conn.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE student_id=?
        """, (student["id"],)).fetchone()[0]

        if total_days == 0:
            percent = 0
        else:
            percent = round((present / total_days) * 100, 1)

        report.append({
            "roll_no": student["roll_no"],
            "name": student["name"],
            "department": student["department"],
            "present": present,
            "percentage": percent
        })

    conn.close()

    return render_template(
        "attendance_percentage.html",
        report=report,
        total_days=total_days
    )

@app.route("/top_students")
def top_students():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    total_days = conn.execute("""
        SELECT COUNT(DISTINCT date)
        FROM attendance
    """).fetchone()[0]

    students = conn.execute("""
        SELECT
            id,
            roll_no,
            name,
            department
        FROM students
    """).fetchall()

    ranking = []

    for student in students:

        present = conn.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE student_id=?
        """, (student["id"],)).fetchone()[0]

        percentage = 0 if total_days == 0 else round((present / total_days) * 100, 1)

        ranking.append({
            "roll_no": student["roll_no"],
            "name": student["name"],
            "department": student["department"],
            "present": present,
            "percentage": percentage
        })

    conn.close()

    ranking.sort(
        key=lambda x: x["percentage"],
        reverse=True
    )

    return render_template(
        "top_students.html",
        ranking=ranking[:10]
    )

@app.route("/monthly_report")
def monthly_report():

    if "admin" not in session:
        return redirect("/")

    month = request.args.get("month")

    conn = get_connection()

    if month:

        records = conn.execute("""
            SELECT
                students.roll_no,
                students.name,
                students.department,
                attendance.date,
                attendance.time,
                attendance.status
            FROM attendance
            JOIN students
                ON attendance.student_id = students.id
            WHERE strftime('%Y-%m', attendance.date)=?
            ORDER BY attendance.date DESC,
                     attendance.time DESC
        """, (month,)).fetchall()

    else:

        records = conn.execute("""
            SELECT
                students.roll_no,
                students.name,
                students.department,
                attendance.date,
                attendance.time,
                attendance.status
            FROM attendance
            JOIN students
                ON attendance.student_id = students.id
            ORDER BY attendance.date DESC,
                     attendance.time DESC
        """).fetchall()

    conn.close()

    return render_template(
        "monthly_report.html",
        records=records,
        month=month
    )

@app.route("/export_pdf")
def export_pdf():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    records = conn.execute("""
        SELECT
            students.roll_no,
            students.name,
            students.department,
            attendance.date,
            attendance.time,
            attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        ORDER BY attendance.date DESC,
                 attendance.time DESC
    """).fetchall()

    conn.close()

    pdf_path = "attendance_report.pdf"

    doc = SimpleDocTemplate(pdf_path)
    styles = getSampleStyleSheet()

    elements = [
        Paragraph("Attendance Report", styles["Heading1"])
    ]

    data = [
        ["Roll No", "Name", "Department", "Date", "Time", "Status"]
    ]

    for row in records:
        data.append([
            row["roll_no"],
            row["name"],
            row["department"],
            row["date"],
            row["time"],
            row["status"]
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.blue),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,1), (-1,-1), colors.beige),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("BOTTOMPADDING", (0,0), (-1,0), 10),
    ]))

    elements.append(table)

    doc.build(elements)

    return send_file(
        pdf_path,
        as_attachment=True
    )

@app.route("/email_report", methods=["POST"])
def email_report():

    if "admin" not in session:
        return redirect("/")

    pdf_file = "attendance_report.pdf"

    if not os.path.exists(pdf_file):
        flash("Please generate the PDF report first.", "warning")
        return redirect("/attendance")

    try:

        msg = EmailMessage()

        from datetime import datetime

        msg["Subject"] = (
            f"Attendance Report - "
            f"{datetime.now().strftime('%d-%m-%Y')}"
        )

        msg["From"] = EMAIL_ADDRESS

        receiver = request.form["receiver"]

        msg["To"] = receiver     

        msg.set_content(
        f"""
        Hello,

        Please find the attached AI Attendance Report.

        Generated on:
        {datetime.now().strftime("%d-%m-%Y %H:%M")}

        Regards,
        AI Attendance Management System
        """
        )

        with open(pdf_file, "rb") as f:

            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="pdf",
                filename="Attendance_Report.pdf"
            )

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                EMAIL_ADDRESS,
                EMAIL_PASSWORD
            )

            smtp.send_message(msg)

        flash(
            "Email sent successfully!",
            "success"
        )

    except Exception as e:

        flash(
            f"Email failed: {e}",
            "danger"
        )

    return redirect("/attendance")

""" @app.route("/settings")
def settings():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    setting = conn.execute(
        "SELECT * FROM settings WHERE id=1"
    ).fetchone()

    conn.close()

    return render_template(
        "settings.html",
        setting=setting
    ) """

@app.route("/student/<int:id>")
def student_profile(id):

    if "admin" not in session:
        return redirect("/")

    college_name = request.form["college_name"]
    camera_index = request.form["camera_index"]
    attendance_start = request.form["attendance_start"]
    attendance_end = request.form["attendance_end"]

    conn = get_connection()

    conn.execute("""

    UPDATE settings

    SET

    college_name=?,

    camera_index=?,

    attendance_start=?,

    attendance_end=?

    WHERE id=1

    """,(

        college_name,

        camera_index,

        attendance_start,

        attendance_end

    ))

    conn.commit()

    conn.close()

    flash(
        "Settings updated successfully!",
        "success"
    )

    return redirect("/settings")

""" @app.route("/student/<int:id>")
def student_profile():

    if "admin" not in session:
        return redirect("/")

    conn = get_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()

    total_classes = conn.execute(
        "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    present = conn.execute(
        
        SELECT COUNT(*)
        FROM attendance
        WHERE student_id=?
        
        (id,)
    ).fetchone()[0]

    absent = max(total_classes - present, 0)

    percentage = (
        round((present / total_classes) * 100, 1)
        if total_classes else 0
    )

    history = conn.execute(
        
        SELECT date,time
        FROM attendance
        WHERE student_id=?
        ORDER BY id DESC
        LIMIT 20
        ,
        (id,)
    ).fetchall()

    conn.close()

    return render_template(
        "student_profile.html",
        student=student,
        percentage=percentage,
        present=present,
        absent=absent,
        total_classes=total_classes,
        history=history
    ) """

@app.route("/import_students")
def import_students():

    if "admin" not in session:
        return redirect("/")

    return render_template("import_students.html")

# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")



# ---------------- RUN ----------------

if __name__ == "__main__":
    app.run(debug=True)