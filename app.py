from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# --------------------------
# Create Users Table
# --------------------------
def create_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

# --------------------------
# Create Complaints Table
# --------------------------
def create_complaint_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            title TEXT,
            description TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

# --------------------------
# Create Admin Table
# --------------------------
def create_admin_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    """)
    # Insert default admin if table is empty
    cursor.execute("SELECT * FROM admin")
    if not cursor.fetchall():
        cursor.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            ("admin", "admin123")  # default credentials
        )
    conn.commit()
    conn.close()

# --------------------------
# Home Page
# --------------------------
@app.route("/")
def home():
    return render_template("index.html")

# --------------------------
# User Register
# --------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )
        conn.commit()
        conn.close()

        return "Registration Successful! Go back to login."
    return render_template("register.html")

# --------------------------
# User Login
# --------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email, password)
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            name = user[1]  # user name
            return redirect(url_for("dashboard", username=name))
        else:
            return "Invalid Email or Password!"

    return render_template("login.html")

# --------------------------
# User Dashboard
# --------------------------
@app.route("/dashboard/<username>")
def dashboard(username):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title, description, status FROM complaints WHERE user_name = ?",
        (username,)
    )
    complaints = cursor.fetchall()
    conn.close()
    return render_template("dashboard.html", name=username, complaints=complaints)

# --------------------------
# Submit Complaint
# --------------------------
@app.route("/submit_complaint/<username>", methods=["GET", "POST"])
def submit_complaint(username):
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO complaints (user_name, title, description, status) VALUES (?, ?, ?, ?)",
            (username, title, description, "Pending")
        )
        conn.commit()
        conn.close()

        return redirect(url_for("dashboard", username=username))

    return render_template("submit_complaint.html")

# --------------------------
# Admin Login
# --------------------------
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM admin WHERE username = ? AND password = ?",
            (username, password)
        )
        admin = cursor.fetchone()
        conn.close()

        if admin:
            return redirect(url_for("admin_dashboard"))
        else:
            return "Invalid Admin Credentials!"

    return render_template("admin_login.html")

# --------------------------
# Admin Dashboard
# --------------------------
@app.route("/admin_dashboard")
def admin_dashboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_name, title, description, status FROM complaints")
    complaints = cursor.fetchall()
    conn.close()

    return render_template("admin_dashboard.html", complaints=complaints)

# --------------------------
# Resolve Complaint
# --------------------------
@app.route("/resolve/<int:complaint_id>")
def resolve(complaint_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE complaints SET status = 'Resolved' WHERE id = ?",
        (complaint_id,)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("admin_dashboard"))

# --------------------------
# Run App
# --------------------------
if __name__ == "__main__":
    create_table()
    create_complaint_table()
    create_admin_table()
    app.run(debug=True)
