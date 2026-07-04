from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"
DATABASE = "database.db"

# ---------------- DB ----------------
def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS guides (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        location TEXT,
        price INTEGER,
        specialty TEXT,
        rating REAL DEFAULT 4.5
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        guide_id INTEGER,
        date TEXT,
        time TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guide_id INTEGER,
        user_email TEXT,
        sender TEXT,
        content TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        guide_id INTEGER,
        user_name TEXT,
        rating INTEGER,
        comment TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    db.commit()
    db.close()

def seed_guides():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    existing = cursor.execute("SELECT COUNT(*) FROM guides").fetchone()[0]

    if existing == 0:
        data = [
            ("Arjun Meena", "Jaipur", 1800, "History", 4.9),
            ("Priya Sharma", "Delhi", 1500, "Food", 4.8),
            ("Rajesh Kumar", "Varanasi", 2000, "Spiritual", 5.0)
        ]

        cursor.executemany(
            "INSERT INTO guides (name, location, price, specialty, rating) VALUES (?, ?, ?, ?, ?)",
            data
        )

        db.commit()

    db.close()

init_db()
if not os.path.exists("seeded.txt"):
    seed_guides()
    open("seeded.txt", "w").close()

# ---------------- ROUTES ----------------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/search")
def search():
    location = request.args.get("location", "")
    db = get_db()
    if location:
        guides = db.execute(
            "SELECT * FROM guides WHERE location LIKE ?",
            (f"%{location}%",)
        ).fetchall()
        message = f"Found {len(guides)} guides for '{location}'" if guides else "No guides found."
    else:
        guides = db.execute("SELECT * FROM guides").fetchall()
        message = ""
    return render_template("search.html", guides=guides, message=message)

# ---------------- AUTH ----------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (request.form["name"], request.form["email"], request.form["password"])
            )
            if request.form.get("is_guide"):
                db.execute(
                    "INSERT INTO guides (name, location, price, specialty) VALUES (?, ?, ?, ?)",
                    (request.form["name"], "To be updated", 0, "General")
                )
            db.commit()
            return redirect("/login")
        except:
            return "Email already exists"

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()

        if user:
            session["user"] = email
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid credentials. Please try again.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ---------------- GUIDES ----------------

@app.route("/guides")
def guides():
    db = get_db()
    guides = db.execute("SELECT * FROM guides").fetchall()
    return render_template("guides.html", guides=guides)


@app.route("/guide/<int:id>")
def guide_detail(id):
    db = get_db()
    guide = db.execute("SELECT * FROM guides WHERE id=?", (id,)).fetchone()
    reviews = db.execute("SELECT * FROM reviews WHERE guide_id=? ORDER BY timestamp DESC", (id,)).fetchall()
    return render_template("guide_profile.html", guide=guide, reviews=reviews)

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user" not in session:
        return redirect("/login")

    db = get_db()

    if request.method == "POST":
        db.execute("UPDATE users SET name=? WHERE email=?",
                   (request.form["name"], session["user"]))
        db.commit()

    user = db.execute("SELECT * FROM users WHERE email=?",
                      (session["user"],)).fetchone()

    return render_template("profile.html", user=user)

@app.route("/dashboard")
def dashboard():
    db = get_db()

    total = db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    upcoming = total
    revenue = total * 1000  # fake calc

    return render_template("dashboard.html",
                           total=total,
                           upcoming=upcoming,
                           revenue=revenue)

# ---------------- BOOKING ----------------

@app.route("/booking/<int:guide_id>", methods=["GET", "POST"])
def booking(guide_id):
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO bookings (user_email, guide_id, date, time) VALUES (?, ?, ?, ?)",
            (session["user"], guide_id, request.form["date"], request.form["time"])
        )
        db.commit()
        booking_id = cursor.lastrowid
        return redirect(f"/payment/{booking_id}")

    return render_template("booking.html", guide_id=guide_id)


@app.route("/payment/<int:booking_id>", methods=["GET", "POST"])
def payment(booking_id):
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        # Simulate payment processing
        return redirect(f"/confirmation/{booking_id}")

    return render_template("payment.html", booking_id=booking_id)


@app.route("/confirmation/<int:booking_id>")
def confirmation(booking_id):
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    
    booking = db.execute("""
        SELECT bookings.*, guides.price 
        FROM bookings 
        JOIN guides ON bookings.guide_id = guides.id 
        WHERE bookings.id = ? AND bookings.user_email = ?
    """, (booking_id, session["user"])).fetchone()

    if not booking:
        return redirect("/my-bookings")

    user = db.execute("SELECT name FROM users WHERE email=?", (session["user"],)).fetchone()
    name = user["name"] if user else "Traveler"

    return render_template("confirmation.html", name=name, date=booking["date"], total=booking["price"])


@app.route("/my-bookings")
def my_bookings():
    if "user" not in session:
        return redirect("/login")

    db = get_db()
    bookings = db.execute("""
    SELECT bookings.*, guides.name, guides.location
    FROM bookings
    JOIN guides ON bookings.guide_id = guides.id
    WHERE bookings.user_email=?
    """, (session["user"],)).fetchall()

    return render_template("my_bookings.html", bookings=bookings)


@app.route("/cancel/<int:id>")
def cancel_booking(id):
    db = get_db()
    db.execute("DELETE FROM bookings WHERE id=?", (id,))
    db.commit()
    return redirect("/my-bookings")


@app.route("/success")
def success():
    return render_template("booking_success.html")

# ---------------- NEW FEATURES ----------------

@app.route("/admin")
def admin():
    db = get_db()
    users = db.execute("SELECT * FROM users").fetchall()
    guides = db.execute("SELECT * FROM guides").fetchall()
    bookings = db.execute("SELECT * FROM bookings").fetchall()
    return render_template("admin.html", users=users, guides=guides, bookings=bookings)

@app.route("/chat/<int:guide_id>", methods=["GET", "POST"])
def chat(guide_id):
    if "user" not in session:
        return redirect("/login")
    
    db = get_db()
    guide = db.execute("SELECT * FROM guides WHERE id=?", (guide_id,)).fetchone()
    
    if request.method == "POST":
        content = request.form.get("content")
        if content:
            db.execute("INSERT INTO messages (guide_id, user_email, sender, content) VALUES (?, ?, ?, ?)",
                       (guide_id, session["user"], "user", content))
            db.commit()
            return redirect(f"/chat/{guide_id}")

    messages = db.execute("SELECT * FROM messages WHERE guide_id=? AND user_email=? ORDER BY timestamp ASC",
                          (guide_id, session["user"])).fetchall()
    
    return render_template("chat.html", guide=guide, messages=messages)

@app.route("/reviews/<int:guide_id>", methods=["GET", "POST"])
def reviews(guide_id):
    db = get_db()
    guide = db.execute("SELECT * FROM guides WHERE id=?", (guide_id,)).fetchone()

    if request.method == "POST":
        if "user" not in session:
            return redirect("/login")
        user = db.execute("SELECT * FROM users WHERE email=?", (session["user"],)).fetchone()
        user_name = user["name"] if user else "Traveler"
        
        rating = request.form.get("rating", 5)
        comment = request.form.get("comment", "")
        db.execute("INSERT INTO reviews (guide_id, user_name, rating, comment) VALUES (?, ?, ?, ?)",
                   (guide_id, user_name, rating, comment))
        db.commit()
        return redirect(f"/guide/{guide_id}")

    all_reviews = db.execute("SELECT * FROM reviews WHERE guide_id=? ORDER BY timestamp DESC", (guide_id,)).fetchall()
    return render_template("reviews.html", guide=guide, reviews=all_reviews)

#---------------------------------------

@app.route("/contact")
def contact():
    return render_template("contact.html")

# ---------------- FORGOT ----------------

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        return "Reset link sent (demo)"
    return render_template("forgot_password.html")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)