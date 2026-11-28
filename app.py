
from flask import Flask, request, redirect, url_for, session
import sqlite3
import os
from functools import wraps
from datetime import datetime

app = Flask(__name__)

# Set these through Windows environment variables
app.secret_key = os.environ["FLASK_SECRET_KEY"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]

DB_NAME = "students.db"


def get_db():
    return sqlite3.connect(DB_NAME)


def setup_database():
    con = get_db()
    con.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            qualification TEXT NOT NULL,
            mobile TEXT NOT NULL,
            submitted_at TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Registration Team</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {
                font-family: Arial;
                background: #eef3ff;
                padding: 20px;
            }
            .container {
                max-width: 450px;
                margin: 30px auto;
                background: white;
                padding: 25px;
                border-radius: 15px;
                box-shadow: 0 3px 15px #ccc;
            }
            h2 {
                text-align: center;
                color: #2456a6;
            }
            input, select {
                width: 100%;
                padding: 12px;
                margin: 8px 0 16px;
                box-sizing: border-box;
                border: 1px solid #ccc;
                border-radius: 7px;
            }
            button {
                width: 100%;
                padding: 13px;
                background: #2456a6;
                color: white;
                border: none;
                border-radius: 7px;
                cursor: pointer;
            }
            .note {
                font-size: 13px;
                color: #555;
            }
        </style>
    </head>
    <body>
      <div class="container">
        <h2>🎓 Student Registration Team</h2>
        <p>Educational Registration Form</p>

        <form action="/register" method="POST">
            <label>Full Name</label>
            <input type="text" name="name"
                   placeholder="Enter your full name"
                   maxlength="100" required>

            <label>Age</label>
            <input type="number" name="age"
                   min="1" max="120"
                   placeholder="Enter your age" required>

            <label>Educational Qualification</label>
            <select name="qualification" required>
                <option value="">Select Qualification</option>
                <option>10th</option>
                <option>Intermediate</option>
                <option>Diploma</option>
                <option>Degree</option>
                <option>BCA</option>
                <option>B.Tech</option>
                <option>Other</option>
            </select>

            <label>Mobile Number</label>
            <input type="tel" name="mobile"
                   pattern="[0-9]{10}"
                   maxlength="10"
                   placeholder="Enter 10 digit mobile number"
                   required>

            <p class="note">
              Your details will be stored for this educational
              survey. They will not be displayed publicly.
            </p>

            <label>
              <input type="checkbox" name="consent"
                     value="yes" required
                     style="width:auto">
              I agree to submit my details for this
              educational survey.
            </label>

            <button type="submit">Submit Registration</button>
        </form>
      </div>
    </body>
    </html>
    """


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    age = request.form.get("age", "")
    qualification = request.form.get("qualification", "")
    mobile = request.form.get("mobile", "").strip()
    consent = request.form.get("consent")

    if not name or not age or not qualification:
        return "Please complete all required fields.", 400

    if not age.isdigit() or not 1 <= int(age) <= 120:
        return "Invalid age.", 400

    if not mobile.isdigit() or len(mobile) != 10:
        return "Enter a valid 10-digit mobile number.", 400

    if consent != "yes":
        return "Consent is required.", 400

    con = get_db()
    con.execute("""
        INSERT INTO students
        (name, age, qualification, mobile, submitted_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name, int(age), qualification, mobile,
        datetime.now().strftime("%d-%m-%Y %H:%M")
    ))
    con.commit()
    con.close()

    return """
    <h2>Registration Successful!</h2>
    <p>Thank you for registering with Student Registration Team.</p>
    <a href="/">Back to Home</a>
    """


@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("dashboard"))

        return "Incorrect password. <a href='/admin/login'>Try again</a>"

    return """
    <h2>Admin Login</h2>
    <form method="POST">
      <input type="password" name="password"
             placeholder="Admin password" required>
      <button type="submit">Login</button>
    </form>
    """


@app.route("/admin")
@admin_required
def dashboard():
    con = get_db()
    rows = con.execute("""
        SELECT id, name, age, qualification, mobile, submitted_at
        FROM students ORDER BY id DESC
    """).fetchall()
    con.close()

    html = """
    <h2>Student Registration Dashboard</h2>
    <p>Total registrations: COUNT</p>
    <table border="1" cellpadding="8">
    <tr>
      <th>ID</th><th>Name</th><th>Age</th>
      <th>Qualification</th><th>Mobile</th><th>Date</th>
    </tr>
    """

    html = html.replace("COUNT", str(len(rows)))

    for r in rows:
        html += "<tr>"
        for value in r:
            safe = str(value).replace("&", "&amp;").replace(
                "<", "&lt;"
            ).replace(">", "&gt;")
            html += f"<td>{safe}</td>"
        html += "</tr>"

    html += """
    </table>
    <p><a href="/admin/logout">Logout</a></p>
    """
    return html


@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

setup_database()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )