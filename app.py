
from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "library_secret"

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
         password="",
        database="library_db"
    )

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user and check_password_hash(user["password"], password):
            session["admin"] = username
            return redirect(url_for("dashboard"))

        return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            db.close()
            return render_template("register.html", error="Username already exists")

        hashed_password = generate_password_hash(password)

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, hashed_password)
        )

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("dashboard.html", books=books)


@app.route("/add", methods=["POST"])
def add_book():
    if "admin" not in session:
        return redirect(url_for("login"))

    title = request.form["title"]
    author = request.form["author"]
    quantity = request.form["quantity"]

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO books (title, author, quantity) VALUES (%s, %s, %s)",
        (title, author, quantity)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("dashboard"))


@app.route("/delete/<int:id>")
def delete_book(id):
    if "admin" not in session:
        return redirect(url_for("login"))

    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM books WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
