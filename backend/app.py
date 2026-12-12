from mysql.connector import Error
from flask_wtf.csrf import CSRFProtect
from datetime import datetime
from flask import Flask, request, render_template, session, redirect, url_for, flash
from database import get_connection
from werkzeug.security import generate_password_hash , check_password_hash
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from environment variables!")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

csrf = CSRFProtect(app)

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET"])
def registration_page():
    return render_template("register.html")


@app.route("/register", methods=["POST"])
def register():
    student_name = request.form.get("name", "").strip()
    student_email = request.form.get("email", "").strip().lower()
    student_password = request.form.get("password", "")

    if not student_name or not student_email or not student_password:
        flash("All fields are required!", "error")
        return redirect(url_for("registration_page"))

    if "@" not in student_email or "." not in student_email.rsplit("@", 1)[-1]:
        flash("Please enter a valid email address!", "error")
        return redirect(url_for("registration_page"))

    if len(student_password) < 8:
        flash("Password must contain at least 8 characters!", "error")
        return redirect(url_for("registration_page"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        cursor.execute(
            "SELECT student_id FROM students WHERE email = %s",
            (student_email,)
        )

        existing_student = cursor.fetchone()

        if existing_student:
            flash("Email already registered!", "error")
            return redirect(url_for("registration_page"))

        hashed_password = generate_password_hash(student_password)

        query = """
            INSERT INTO students (name, email, password_hash)
            VALUES (%s, %s, %s)
        """

        values = (student_name, student_email, hashed_password)

        cursor.execute(query, values)
        conn.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login_page"))

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash("Registration failed due to a database error. Please try again.", "error")
        return redirect(url_for("registration_page"))

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()
    

@app.route("/students")
def view_students():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        # Never expose password hashes or other authentication data.
        cursor.execute("SELECT student_id, name, email FROM students")
        students = cursor.fetchall()
        return str(students)
    except Error:
        flash("Unable to load student records. Please try again!", "error")
        return redirect(url_for("dashboard"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/update_student", methods=["POST"])
def update_student():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    try:
        student_id = int(request.form.get("student_id", ""))
        if student_id <= 0 or student_id != int(session["student_id"]):
            raise ValueError
    except (ValueError, TypeError):
        flash("Invalid student ID or unauthorized request!", "error")
        return redirect(url_for("profile"))

    student_name = request.form.get("name", "").strip()
    student_email = request.form.get("email", "").strip().lower()
    if not student_name or not student_email:
        flash("Name and email are required!", "error")
        return redirect(url_for("profile"))
    if "@" not in student_email or "." not in student_email.rsplit("@", 1)[-1]:
        flash("Invalid email!", "error")
        return redirect(url_for("profile"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute(
            "SELECT student_id FROM students WHERE email = %s AND student_id != %s",
            (student_email, student_id)
        )
        if cursor.fetchone():
            flash("Email already registered!", "error")
            return redirect(url_for("profile"))

        cursor.execute(
            "UPDATE students SET name = %s, email = %s WHERE student_id = %s",
            (student_name, student_email, student_id)
        )
        if cursor.rowcount == 0:
            flash("Student not found or no changes made!", "error")
            return redirect(url_for("profile"))
        conn.commit()
        session["student_name"] = student_name
        flash("Student details updated successfully!", "success")
        return redirect(url_for("profile"))
    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass
        flash("Unable to update student details. Please try again!", "error")
        return redirect(url_for("profile"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/delete_student", methods=["POST"])
def delete_student():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    try:
        student_id = int(request.form.get("student_id", ""))
        if student_id <= 0 or student_id != int(session["student_id"]):
            raise ValueError
    except (ValueError, TypeError):
        flash("Invalid student ID or unauthorized request!", "error")
        return redirect(url_for("profile"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
        if cursor.rowcount == 0:
            flash("Student not found!", "error")
            return redirect(url_for("profile"))
        conn.commit()
        session.clear()
        flash("Student account deleted successfully!", "success")
        return redirect(url_for("registration_page"))
    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass
        flash("Unable to delete student. Please try again!", "error")
        return redirect(url_for("profile"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/add_skill", methods=["GET"])
def add_skill_page():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    return render_template("add_skill.html")
@app.route("/add_skill", methods=["POST"])
def add_skill():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    skill_name = request.form.get("skill_name", "").strip()
    skill_type = request.form.get("skill_type", "").strip()
    description = request.form.get("description", "").strip()

    if not skill_name or not skill_type:
        flash("Skill name and type are required!", "error")
        return redirect(url_for("add_skill_page"))

    if skill_type not in ["Can Teach", "Want to Learn"]:
        flash("Please select a valid skill type!", "error")
        return redirect(url_for("add_skill_page"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = %s",
            (student_id,)
        )

        if not cursor.fetchone():
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))

        cursor.execute(
            """INSERT INTO skills
            (student_id, skill_name, skill_type, description)
            VALUES (%s, %s, %s, %s)""",
            (student_id, skill_name, skill_type, description)
        )

        conn.commit()

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash("Unable to add skill due to a database error. Please try again!", "error")
        return redirect(url_for("add_skill_page"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    flash("Skill added successfully!", "success")
    return redirect(url_for("view_skills"))

@app.route("/skills")
def view_skills():

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute(
        "SELECT student_id FROM students WHERE student_id = %s",
        (session["student_id"],)
    )

        if not cursor.fetchone():
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))
        cursor.execute("""
            SELECT skills.skill_id,
                students.name,
                skills.skill_name,
                skills.skill_type,
                skills.description
            FROM skills
            JOIN students
            ON skills.student_id = students.student_id
        """)

        skills = cursor.fetchall()

    except Error:
        flash("Unable to load skills due to a database error. Please try again!", "error")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


    return render_template("skills.html", skills=skills)

@app.route("/update_skill", methods=["GET"])
def update_skill_page():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))
    return render_template("update_skill.html")


@app.route("/update_skill", methods=["POST"])
def update_skill():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]
    try:
        skill_id = int(request.form.get("skill_id", ""))
        if skill_id <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash("Invalid skill ID!", "error")
        return redirect(url_for("update_skill_page"))

    skill_name = request.form.get("skill_name", "").strip()
    skill_type = request.form.get("skill_type", "").strip()
    description = request.form.get("description", "").strip()
    if not skill_name or skill_type not in ["Can Teach", "Want to Learn"]:
        flash("Please enter a skill name and select a valid skill type!", "error")
        return redirect(url_for("update_skill_page"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT student_id FROM students WHERE student_id = %s", (student_id,))
        if not cursor.fetchone():
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))

        cursor.execute("""UPDATE skills
            SET skill_name = %s, skill_type = %s, description = %s
            WHERE skill_id = %s AND student_id = %s""",
            (skill_name, skill_type, description, skill_id, student_id))
        if cursor.rowcount == 0:
            flash("Skill not found or you are not authorized to update it!", "error")
            return redirect(url_for("update_skill_page"))
        conn.commit()
        flash("Skill updated successfully!", "success")
        return redirect(url_for("view_skills"))
    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass
        flash("Unable to update skill due to a database error. Please try again!", "error")
        return redirect(url_for("update_skill_page"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/delete_skill", methods=["GET"])
def delete_skill_page():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))
    return render_template("delete_skill.html")


@app.route("/delete_skill", methods=["POST"])
def delete_skill():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]
    try:
        skill_id = int(request.form.get("skill_id", ""))
        if skill_id <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash("Invalid skill ID!", "error")
        return redirect(url_for("delete_skill_page"))

    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("DELETE FROM skills WHERE skill_id = %s AND student_id = %s", (skill_id, student_id))
        if cursor.rowcount == 0:
            flash("Skill not found or you are not authorized to delete it!", "error")
            return redirect(url_for("delete_skill_page"))
        conn.commit()
        flash("Skill deleted successfully!", "success")
        return redirect(url_for("view_skills"))
    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass
        flash("Unable to delete skill due to a database error. Please try again!", "error")
        return redirect(url_for("delete_skill_page"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/search_skills")
def search_skills():

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    skill_name = request.args.get("skill_name", "").strip()

    if not skill_name:
        return render_template(
        "search_skills.html",
        skills=[],
        searched=False
    )

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute(
        "SELECT student_id FROM students WHERE student_id = %s",
        (session["student_id"],)
    )

        if not cursor.fetchone():
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))
        cursor.execute("""
            SELECT skills.skill_id, students.name,
                skills.skill_name, skills.skill_type,
                skills.description
            FROM skills
            JOIN students
            ON skills.student_id = students.student_id
            WHERE skills.skill_name LIKE %s
        """, (f"%{skill_name}%",))

        skills = cursor.fetchall()
    except Error:
        flash("Unable to search skills due to a database error. Please try again!", "error")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        
    return render_template(
        "search_skills.html",
        skills=skills,
        searched=True
    )




@app.route("/send_request", methods=["GET", "POST"])
def send_request():

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    sender_id = session["student_id"]

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        # Verify that sender exists in database
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """, (sender_id,))

        student = cursor.fetchone()

        if not student:
            session.clear()
            flash("Invalid student session. Please login again!", "error")
            return redirect(url_for("login_page"))

        # Display available skills
        if request.method == "GET":

            cursor.execute("""
                SELECT
                    skills.skill_id,
                    skills.skill_name,
                    students.name
                FROM skills
                JOIN students
                    ON skills.student_id = students.student_id
                WHERE skills.student_id != %s
                AND skills.skill_type = 'Can Teach'
            """, (sender_id,))

            available_skills = cursor.fetchall()

            return render_template(
                "send_request.html",
                skills=available_skills
            )

        # Process submitted request
        skill_id = request.form.get("skill_id", "").strip()
        message = request.form.get("message", "").strip()

        # Validate skill ID format
        try:
            skill_id = int(skill_id)
            if skill_id <= 0:
                raise ValueError
        except ValueError:
            flash("Invalid skill ID!", "error")
            return redirect(url_for("send_request"))

        # Validate message
        if not message:
            flash("Please enter a message!", "error")
            return redirect(url_for("send_request"))

        # Validate skill and receiver
        cursor.execute("""
            SELECT skills.student_id
            FROM skills
            JOIN students
                ON skills.student_id = students.student_id
            WHERE skills.skill_id = %s
            AND skills.skill_type = 'Can Teach'
        """, (skill_id,))

        skill = cursor.fetchone()

        if not skill:
            flash("Invalid skill details!", "error")
            return redirect(url_for("send_request"))

        receiver_id = skill[0]

        # Prevent self-request
        if sender_id == receiver_id:
            flash("You cannot send a request to yourself!", "error")
            return redirect(url_for("send_request"))

        # Prevent duplicate requests
        cursor.execute("""
            SELECT 1
            FROM exchange_requests
            WHERE sender_id = %s
            AND skill_id = %s
            LIMIT 1
        """, (sender_id, skill_id))

        existing_request = cursor.fetchone()

        if existing_request:
            flash("You have already sent a request for this skill!", "error")
            return redirect(url_for("send_request"))

        # Insert exchange request
        cursor.execute("""
            INSERT INTO exchange_requests
            (sender_id, receiver_id, skill_id, message)
            VALUES (%s, %s, %s, %s)
        """, (sender_id, receiver_id, skill_id, message))

        conn.commit()

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash("Unable to process your request due to a database error. Please try again!", "error")
        return redirect(url_for("send_request"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    flash("Skill exchange request sent successfully!", "success")
    return redirect(url_for("sent_requests"))



@app.route("/exchange_requests")
def view_exchange_requests():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("""SELECT
                exchange_requests.request_id,
                sender.name,
                receiver.name,
                skills.skill_name,
                exchange_requests.message,
                exchange_requests.status,
                exchange_requests.request_date
            FROM exchange_requests
            JOIN students AS sender
                ON exchange_requests.sender_id = sender.student_id
            JOIN students AS receiver
                ON exchange_requests.receiver_id = receiver.student_id
            JOIN skills ON exchange_requests.skill_id = skills.skill_id
            WHERE exchange_requests.sender_id = %s
               OR exchange_requests.receiver_id = %s""", (student_id, student_id))
        requests_list = cursor.fetchall()
        return str(requests_list)
    except Error:
        flash("Unable to load exchange requests. Please try again!", "error")
        return redirect(url_for("dashboard"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/update_request_status", methods=["POST"])
def update_request_status():

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    # Validate request ID
    try:
        request_id = int(request.form.get("request_id", ""))
        if request_id <= 0:
            raise ValueError
    except ValueError:
        flash("Invalid request ID!", "error")
        return redirect(url_for("received_requests"))

    # Validate status
    status = request.form.get("status", "").strip()

    if status not in ["Accepted", "Rejected"]:
        flash("Invalid request status!", "error")
        return redirect(url_for("received_requests"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        # Verify student exists
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            session.clear()
            flash("Invalid student session. Please login again!", "error")
            return redirect(url_for("login_page"))

        # Update request only if pending and received
        cursor.execute("""
            UPDATE exchange_requests
            SET status = %s
            WHERE request_id = %s
            AND receiver_id = %s
            AND status = 'Pending'
        """, (status, request_id, student_id))

        if cursor.rowcount == 0:
            flash("Request not found or already processed!", "error")
            return redirect(url_for("received_requests"))

        conn.commit()

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash("Unable to update request due to a database error. Please try again!", "error")
        return redirect(url_for("received_requests"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    flash(f"Request {status.lower()} successfully!", "success")
    return redirect(url_for("received_requests"))




@app.route("/sent_requests")
def sent_requests():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("""SELECT
                exchange_requests.request_id,
                receiver.name,
                skills.skill_name,
                exchange_requests.message,
                exchange_requests.status,
                exchange_requests.request_date
            FROM exchange_requests
            JOIN students AS receiver
                ON exchange_requests.receiver_id = receiver.student_id
            JOIN skills ON exchange_requests.skill_id = skills.skill_id
            WHERE exchange_requests.sender_id = %s""", (student_id,))
        requests_list = cursor.fetchall()
        return render_template("sent_requests.html", requests=requests_list)
    except Error:
        flash("Unable to load sent requests. Please try again!", "error")
        return redirect(url_for("dashboard"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/received_requests")
def received_requests():
    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT student_id FROM students WHERE student_id = %s", (student_id,))
        if not cursor.fetchone():
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))

        cursor.execute("""SELECT
                exchange_requests.request_id,
                sender.name,
                skills.skill_name,
                exchange_requests.message,
                exchange_requests.status,
                exchange_requests.request_date
            FROM exchange_requests
            JOIN students AS sender
                ON exchange_requests.sender_id = sender.student_id
            JOIN skills ON exchange_requests.skill_id = skills.skill_id
            WHERE exchange_requests.receiver_id = %s""", (student_id,))
        requests_list = cursor.fetchall()
        return render_template("received_requests.html", requests=requests_list)
    except Error:
        flash("Unable to load received requests. Please try again!", "error")
        return redirect(url_for("dashboard"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


@app.route("/exchange_details/<int:request_id>", methods=["GET", "POST"])

def exchange_details(request_id):

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    if request_id <= 0:
        flash("Invalid request ID!", "error")
        return redirect(url_for("dashboard"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        # Verify student exists
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            session.clear()
            flash("Invalid student session. Please login again!", "error")
            return redirect(url_for("login_page"))

        # Fetch exchange details
        cursor.execute("""
            SELECT
                er.request_id,
                er.sender_id,
                er.receiver_id,
                sender.name,
                sender.email,
                receiver.name,
                receiver.email,
                skills.skill_name,
                er.message,
                er.learning_method,
                DATE_FORMAT(er.session_date, '%Y-%m-%d'),
                TIME_FORMAT(er.session_time, '%H:%i'),
                er.meeting_details,
                er.status,
                er.exchange_status
            FROM exchange_requests AS er
            JOIN students AS sender
                ON er.sender_id = sender.student_id
            JOIN students AS receiver
                ON er.receiver_id = receiver.student_id
            JOIN skills
                ON er.skill_id = skills.skill_id
            WHERE er.request_id = %s
        """, (request_id,))

        exchange = cursor.fetchone()

        if not exchange:
            flash("Exchange request not found!", "error")
            return redirect(url_for("dashboard"))

        # Verify sender or receiver authorization
        if student_id not in (exchange[1], exchange[2]):
            flash("You are not authorized to view this exchange!", "error")
            return redirect(url_for("dashboard"))

        # Only accepted requests can access details
        if exchange[13] != "Accepted":
            flash(
                "Exchange details are available only for accepted requests!",
                "error"
            )
            return redirect(url_for("dashboard"))

        if request.method == "POST":

            learning_method = request.form.get("learning_method", "").strip()
            session_date = request.form.get("session_date", "").strip()
            session_time = request.form.get("session_time", "").strip()
            meeting_details = request.form.get("meeting_details", "").strip()

            if learning_method not in ["Online", "Offline"]:
                flash("Please select a valid learning method!", "error")

            elif not session_date or not session_time:
                flash("Please select the session date and time!", "error")

            else:
                try:
                    selected_date = datetime.strptime(
                        session_date, "%Y-%m-%d"
                    ).date()

                    selected_time = datetime.strptime(
                        session_time, "%H:%M"
                    ).time()

                    selected_datetime = datetime.combine(
                        selected_date, selected_time
                    )

                    if selected_datetime <= datetime.now():
                        flash(
                            "Please select a future date and time!",
                            "error"
                        )

                    else:
                        cursor.execute("""
                            UPDATE exchange_requests
                            SET learning_method = %s,
                                session_date = %s,
                                session_time = %s,
                                meeting_details = %s
                            WHERE request_id = %s
                            AND status = 'Accepted'
                            AND (sender_id = %s OR receiver_id = %s)
                        """, (
                            learning_method,
                            session_date,
                            session_time,
                            meeting_details,
                            request_id,
                            student_id,
                            student_id
                        ))

                        if cursor.rowcount == 0:
                            flash(
                                "Unable to update exchange schedule!",
                                "error"
                            )
                        else:
                            conn.commit()
                            flash(
                                "Exchange schedule saved successfully!",
                                "success"
                            )

                        return redirect(
                            url_for(
                                "exchange_details",
                                request_id=request_id
                            )
                        )

                except ValueError:
                    flash("Please enter a valid date and time!", "error")

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash(
            "Unable to load or update exchange details due to a database error. Please try again!",
            "error"
        )
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        "exchange_details.html",
        exchange=exchange
    )



@app.route("/update_exchange_progress/<int:request_id>", methods=["POST"])
def update_exchange_progress(request_id):

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    if request_id <= 0:
        flash("Invalid request ID!", "error")
        return redirect(url_for("dashboard"))

    exchange_status = request.form.get("exchange_status", "").strip()

    if exchange_status not in ["Scheduled", "In Progress", "Completed"]:
        flash("Invalid exchange status!", "error")
        return redirect(url_for("exchange_details", request_id=request_id))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        # Verify student exists
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))

        # Verify that this student is part of the accepted exchange
        cursor.execute("""
            SELECT request_id
            FROM exchange_requests
            WHERE request_id = %s
            AND status = 'Accepted'
            AND (sender_id = %s OR receiver_id = %s)
        """, (request_id, student_id, student_id))

        exchange = cursor.fetchone()

        if not exchange:
            flash("You are not authorized to update this exchange!", "error")
            return redirect(url_for("dashboard"))

        # Update exchange progress
        cursor.execute("""
            UPDATE exchange_requests
            SET exchange_status = %s
            WHERE request_id = %s
            AND status = 'Accepted'
            AND (sender_id = %s OR receiver_id = %s)
        """, (exchange_status, request_id, student_id, student_id))

        if cursor.rowcount == 0:
            flash("Unable to update exchange progress!", "error")
        else:
            conn.commit()
            flash("Exchange progress updated successfully!", "success")

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash("Unable to update exchange progress due to a database error. Please try again!", "error")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for("exchange_details", request_id=request_id))


@app.route("/submit_feedback/<int:request_id>", methods=["POST"])

def submit_feedback(request_id):

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    if request_id <= 0:
        flash("Invalid request ID!", "error")
        return redirect(url_for("dashboard"))

    rating = request.form.get("rating", "").strip()
    feedback = request.form.get("feedback", "").strip()

    # Validate rating
    if rating not in ["1", "2", "3", "4", "5"]:
        flash("Please select a valid rating!", "error")
        return redirect(url_for("exchange_details", request_id=request_id))

    # Validate feedback
    if not feedback:
        flash("Please enter your feedback!", "error")
        return redirect(url_for("exchange_details", request_id=request_id))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        # Verify student exists
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))

        # Check exchange and student authorization
        cursor.execute("""
            SELECT sender_id, receiver_id
            FROM exchange_requests
            WHERE request_id = %s
            AND status = 'Accepted'
            AND exchange_status = 'Completed'
            AND (sender_id = %s OR receiver_id = %s)
        """, (request_id, student_id, student_id))

        exchange = cursor.fetchone()

        if not exchange:
            flash(
                "Feedback is available only to students in a completed exchange!",
                "error"
            )
            return redirect(url_for("dashboard"))

        # Identify the other student as the reviewee
        if student_id == exchange[0]:
            reviewee_id = exchange[1]
        else:
            reviewee_id = exchange[0]

        # Prevent duplicate feedback
        cursor.execute("""
            SELECT feedback_id
            FROM exchange_feedback
            WHERE request_id = %s
            AND reviewer_id = %s
            LIMIT 1
        """, (request_id, student_id))

        existing_feedback = cursor.fetchone()

        if existing_feedback:
            flash(
                "You have already submitted feedback for this exchange!",
                "error"
            )
            return redirect(
                url_for("exchange_details", request_id=request_id)
            )

        # Save feedback
        cursor.execute("""
            INSERT INTO exchange_feedback
            (request_id, reviewer_id, reviewee_id, rating, feedback)
            VALUES (%s, %s, %s, %s, %s)
        """, (request_id, student_id, reviewee_id, int(rating), feedback))

        conn.commit()

    except Error:
        if conn:
            try:
                conn.rollback()
            except Error:
                pass

        flash(
            "Unable to submit feedback due to a database error. Please try again!",
            "error"
        )
        return redirect(
            url_for("exchange_details", request_id=request_id)
        )

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    flash("Feedback submitted successfully!", "success")

    return redirect(url_for("exchange_details", request_id=request_id))




@app.route("/my_feedback")
def my_feedback():

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        # Verify that the student account exists
        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = %s
            LIMIT 1
        """, (student_id,))

        if not cursor.fetchone():
            session.clear()
            flash("Student account not found. Please login again!", "error")
            return redirect(url_for("login_page"))

        # Fetch feedback received by the logged-in student
        cursor.execute("""
            SELECT
                students.name,
                skills.skill_name,
                exchange_feedback.rating,
                exchange_feedback.feedback,
                exchange_feedback.created_at
            FROM exchange_feedback
            JOIN students
                ON exchange_feedback.reviewer_id = students.student_id
            JOIN exchange_requests
                ON exchange_feedback.request_id = exchange_requests.request_id
            JOIN skills
                ON exchange_requests.skill_id = skills.skill_id
            WHERE exchange_feedback.reviewee_id = %s
            ORDER BY exchange_feedback.created_at DESC
        """, (student_id,))

        feedback_list = cursor.fetchall()

        return render_template(
            "my_feedback.html",
            feedback_list=feedback_list
        )

    except Error:
        if conn:
            conn.rollback()

        flash("Something went wrong while loading feedback!", "error")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")
@app.route("/login", methods=["POST"])
def login():
    student_email = request.form.get("email", "").strip().lower()
    student_password = request.form.get("password", "")

    if not student_email or not student_password:
        flash("Please enter email and password!", "error")
        return redirect(url_for("login_page"))

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        cursor.execute(
            "SELECT student_id, name, password_hash FROM students WHERE email = %s",
            (student_email,)
        )

        student = cursor.fetchone()

    except Error:
        flash("Unable to login due to a database error. Please try again!", "error")
        return redirect(url_for("login_page"))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    if not student:
        flash("Invalid email or password!", "error")
        return redirect(url_for("login_page"))

    if not check_password_hash(student[2], student_password):
        flash("Invalid email or password!", "error")
        return redirect(url_for("login_page"))
    session.clear()
    session["student_id"] = student[0]
    session["student_name"] = student[1]
    flash("Login successful! Welcome to SkillSwap.", "success")
    return redirect(url_for("dashboard"))



@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "student_id" not in session:
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    conn = get_connection()
    cursor = conn.cursor()

    # Update profile information
    if request.method == "POST":

        student_name = request.form.get("name", "").strip()
        student_email = request.form.get("email", "").strip().lower()

        if not student_name or not student_email:
            cursor.close()
            conn.close()
            flash("Name and email are required!", "error")
            return redirect(url_for("profile"))

        if "@" not in student_email or "." not in student_email:
            cursor.close()
            conn.close()
            flash("Please enter a valid email address!", "error")
            return redirect(url_for("profile"))

        cursor.execute("""
            SELECT student_id
            FROM students
            WHERE email = %s AND student_id != %s
        """, (student_email, student_id))

        if cursor.fetchone():
            cursor.close()
            conn.close()
            flash("This email is already registered!", "error")
            return redirect(url_for("profile"))

        cursor.execute("""
            UPDATE students
            SET name = %s, email = %s
            WHERE student_id = %s
        """, (student_name, student_email, student_id))

        conn.commit()

        session["student_name"] = student_name

        cursor.close()
        conn.close()

        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile"))

    # Fetch student information
    cursor.execute("""
        SELECT student_id, name, email
        FROM students
        WHERE student_id = %s
    """, (student_id,))

    student = cursor.fetchone()

    if not student:
        cursor.close()
        conn.close()

        session.clear()

        flash("Student account not found. Please login again!", "error")
        return redirect(url_for("login_page"))

    # Get average rating and total reviews
    cursor.execute("""
        SELECT
            ROUND(AVG(rating), 1),
            COUNT(*)
        FROM exchange_feedback
        WHERE reviewee_id = %s
    """, (student_id,))

    rating_summary = cursor.fetchone()

    # Get all reviews received by this student
    cursor.execute("""
        SELECT
            reviewer.name,
            feedback.rating,
            feedback.feedback,
            feedback.created_at,
            skills.skill_name
        FROM exchange_feedback AS feedback
        JOIN students AS reviewer
            ON feedback.reviewer_id = reviewer.student_id
        JOIN exchange_requests AS er
            ON feedback.request_id = er.request_id
        JOIN skills
            ON er.skill_id = skills.skill_id
        WHERE feedback.reviewee_id = %s
        ORDER BY feedback.created_at DESC
    """, (student_id,))

    reviews = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "profile.html",
        student=student,
        rating_summary=rating_summary,
        reviews=reviews
    )



@app.route("/change_password", methods=["POST"])
def change_password():

    if "student_id" not in session:
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    cursor.execute("""
        SELECT password_hash
        FROM students
        WHERE student_id = %s
    """, (student_id,))

    result = cursor.fetchone()

    if not result:
        cursor.close()
        conn.close()
        session.clear()
        flash("Student account not found. Please login again!", "error")
        return redirect(url_for("login_page"))

    if not check_password_hash(result[0], current_password):
        flash("Current password is incorrect!", "error")

    elif len(new_password) < 8:
        flash("New password must contain at least 8 characters!", "error")

    elif new_password != confirm_password:
        flash("New passwords do not match!", "error")

    elif current_password == new_password:
        flash("New password must be different from current password!", "error")

    else:
        new_password_hash = generate_password_hash(new_password)

        cursor.execute("""
            UPDATE students
            SET password_hash = %s
            WHERE student_id = %s
        """, (new_password_hash, student_id))

        conn.commit()
        flash("Password changed successfully!", "success")

    cursor.close()
    conn.close()

    return redirect(url_for("profile"))



@app.route("/dashboard")
def dashboard():

    if "student_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("login_page"))

    student_id = session["student_id"]

    conn = get_connection()
    cursor = conn.cursor()

    # Fetch student profile
    cursor.execute("""
        SELECT student_id, name, email
        FROM students
        WHERE student_id = %s
    """, (student_id,))

    student = cursor.fetchone()
    if not student:
        cursor.close()
        conn.close()
        session.clear()
        flash("Student account not found. Please login again!", "error")
        return redirect(url_for("login_page"))

    # Count skills added by the student
    cursor.execute("""
        SELECT COUNT(*)
        FROM skills
        WHERE student_id = %s
    """, (student_id,))

    total_skills = cursor.fetchone()[0]

    # Count sent requests
    cursor.execute("""
        SELECT COUNT(*)
        FROM exchange_requests
        WHERE sender_id = %s
    """, (student_id,))

    sent_requests = cursor.fetchone()[0]

    # Count received requests
    cursor.execute("""
        SELECT COUNT(*)
        FROM exchange_requests
        WHERE receiver_id = %s
    """, (student_id,))

    received_requests = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        student=student,
        total_skills=total_skills,
        sent_requests=sent_requests,
        received_requests=received_requests
    )


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()

    flash("You have logged out successfully!", "success")

    return redirect(url_for("login_page"))

if __name__ == "__main__":
    app.run(debug=False)