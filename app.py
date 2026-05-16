from flask import Flask, render_template, request, redirect, url_for, jsonify
from functools import wraps
import mysql.connector
from datetime import datetime

app = Flask(__name__)
app.secret_key = "registrar2026"

@app.context_processor
def inject_now():
    return {"now": datetime.now()}

# ─────────────────────────────────────────────
#  DB CONFIG — change these to match your MySQL
# ─────────────────────────────────────────────
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "registrar_user",
    "password": "registrar123",
    "database": "registrar_db"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)


# ── AUTH ──────────────────────────────────────
from flask import session, flash

def staff_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "staff":
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        role     = request.form["role"]
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role=%s",
                       (username, password, role))
        user = cursor.fetchone()
        cursor.close(); db.close()
        if user:
            session["user_id"]    = user["id"]
            session["username"]   = user["username"]
            session["full_name"]  = user["full_name"]
            session["role"]       = user["role"]
            session["student_id"] = user.get("student_id", "")
            return redirect(url_for("dashboard") if role=="staff" else url_for("index"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username,password,full_name,student_id,role) VALUES (%s,%s,%s,%s,'student')",
                (request.form["username"].strip(), request.form["password"].strip(),
                 request.form["full_name"].strip(), request.form["student_id"].strip())
            )
            db.commit()
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except:
            flash("Username already exists.", "danger")
        finally:
            cursor.close(); db.close()
    return render_template("register.html")

# ──────────────────────────────
#  STUDENT ROUTES
# ──────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/request", methods=["GET", "POST"])
def student_request():
    if request.method == "GET":
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM document_types WHERE is_active = 1")
        docs = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template("request_form.html", documents=docs)

    # POST — save the request
    db = get_db()
    cursor = db.cursor()
    try:
        student_id   = request.form["student_id"].strip()
        full_name    = request.form["full_name"].strip()
        course       = request.form["course"].strip()
        year_level   = request.form["year_level"].strip()
        contact      = request.form["contact"].strip()
        purpose      = request.form["purpose"].strip()

        # Insert main request row
        cursor.execute("""
            INSERT INTO requests (student_id, full_name, course, year_level, contact, purpose, status, created_at)
            VALUES (%s,%s,%s,%s,%s,%s,'Pending',NOW())
        """, (student_id, full_name, course, year_level, contact, purpose))
        request_id = cursor.lastrowid

        # Insert document items
        doc_ids   = request.form.getlist("doc_id")
        doc_copies = request.form.getlist("copies")
        for doc_id, copies in zip(doc_ids, doc_copies):
            copies = int(copies)
            if copies > 0:
                cursor.execute("""
                    INSERT INTO request_items (request_id, doc_type_id, copies)
                    VALUES (%s,%s,%s)
                """, (request_id, doc_id, copies))

        # Assign queue number (daily sequence)
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("SELECT COUNT(*) FROM queue WHERE DATE(created_at)=%s", (today,))
        count = cursor.fetchone()[0]
        queue_number = count + 1

        cursor.execute("""
            INSERT INTO queue (request_id, queue_number, created_at)
            VALUES (%s,%s,NOW())
        """, (request_id, queue_number))

        db.commit()
        return redirect(url_for("confirmation", request_id=request_id))

    except Exception as e:
        db.rollback()
        return f"Error: {e}", 500
    finally:
        cursor.close()
        db.close()


@app.route("/confirmation/<int:request_id>")
def confirmation(request_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT r.*, q.queue_number
        FROM requests r
        JOIN queue q ON q.request_id = r.id
        WHERE r.id = %s
    """, (request_id,))
    req = cursor.fetchone()

    cursor.execute("""
        SELECT ri.copies, dt.name AS doc_name, dt.fee
        FROM request_items ri
        JOIN document_types dt ON dt.id = ri.doc_type_id
        WHERE ri.request_id = %s
    """, (request_id,))
    items = cursor.fetchall()

    total_fee = sum(i["copies"] * i["fee"] for i in items)

    cursor.close()
    db.close()
    return render_template("confirmation.html", req=req, items=items, total_fee=total_fee)


@app.route("/track")
def track():
    return render_template("track.html")


@app.route("/track/status")
def track_status():
    queue_number = request.args.get("q", "").strip()
    student_id   = request.args.get("sid", "").strip()
    if not queue_number and not student_id:
        return jsonify({"error": "Provide a queue number or student ID"}), 400

    db = get_db()
    cursor = db.cursor(dictionary=True)

    if queue_number:
        cursor.execute("""
            SELECT r.full_name, r.status, r.student_id, r.course, r.year_level,
                   q.queue_number, r.created_at
            FROM queue q
            JOIN requests r ON r.id = q.request_id
            WHERE q.queue_number = %s AND DATE(q.created_at) = CURDATE()
        """, (queue_number,))
    else:
        cursor.execute("""
            SELECT r.full_name, r.status, r.student_id, r.course, r.year_level,
                   q.queue_number, r.created_at
            FROM queue q
            JOIN requests r ON r.id = q.request_id
            WHERE r.student_id = %s AND DATE(q.created_at) = CURDATE()
            ORDER BY q.id DESC LIMIT 1
        """, (student_id,))

    result = cursor.fetchone()
    cursor.close()
    db.close()

    if not result:
        return jsonify({"error": "No record found for today"}), 404

    result["created_at"] = result["created_at"].strftime("%B %d, %Y %I:%M %p") if result["created_at"] else "N/A"
    return jsonify(result)


# ──────────────────────────────
#  REGISTRAR / CASHIER DASHBOARD
# ──────────────────────────────

@app.route("/dashboard")
@staff_required
def dashboard():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.id, r.full_name, r.student_id, r.course, r.year_level,
               r.purpose, r.status, r.created_at, q.queue_number
        FROM requests r
        JOIN queue q ON q.request_id = r.id
        WHERE DATE(r.created_at) = CURDATE()
        ORDER BY q.queue_number ASC
    """)
    requests_list = cursor.fetchall()

    for req in requests_list:
        cursor.execute("""
            SELECT ri.copies, dt.name AS doc_name, dt.fee
            FROM request_items ri
            JOIN document_types dt ON dt.id = ri.doc_type_id
            WHERE ri.request_id = %s
        """, (req["id"],))
        req["docs"] = cursor.fetchall()
        req["total_fee"] = sum(i["copies"] * i["fee"] for i in req["docs"])
        req["created_at"] = req["created_at"].strftime("%I:%M %p")

    cursor.close()
    db.close()
    return render_template("dashboard.html", requests=requests_list)


@app.route("/dashboard/update_status", methods=["POST"])
def update_status():
    request_id = request.form["request_id"]
    new_status  = request.form["status"]
    valid = ["Pending", "Processing", "Ready for Release", "Released"]
    if new_status not in valid:
        return jsonify({"error": "Invalid status"}), 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE requests SET status=%s WHERE id=%s", (new_status, request_id))
    db.commit()
    cursor.close()
    db.close()
    return jsonify({"success": True, "new_status": new_status})


# ──────────────────────────────
#  DISPLAY BOARD (big screen)
# ──────────────────────────────

@app.route("/display")
def display():
    return render_template("display.html")


@app.route("/display/data")
def display_data():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT q.queue_number, r.full_name, r.status
        FROM queue q
        JOIN requests r ON r.id = q.request_id
        WHERE DATE(q.created_at) = CURDATE()
        ORDER BY q.queue_number ASC
        LIMIT 20
    """)
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify(rows)


if __name__ == "__main__":
    app.run(debug=True)
