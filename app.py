import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, extract_text, extract_salary, extract_irpf, extract_gross, eur

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["eur"] = eur

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///project.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Home page"""

    # Initialize db
    rows = db.execute(
        "SELECT * FROM files JOIN users ON files.id = users.id WHERE users.id = ?",
        session["user_id"]
    )
    print("Rows: ", rows)

    total = 0

    # If user has no data yet
    if not rows:
        return render_template("home.html", total=total)
    else:
        for row in rows:
            total += row["salary"]
    print("Total: ", total)

    return render_template("home.html", total=total, rows=rows)


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload_files():
    """Upload files"""

    if request.method == "POST":
        files = request.files.getlist('files')

        # Check if no files were uploaded or if filenames are empty
        if not files or all(file.filename == "" for file in files):
            flash('No files attached!')
            return redirect("/upload")

        else:
            value_01 = "LIQUIDO A PERCIBIR"
            value_02 = "Retencion IRPF dinerario"
            value_03 = "TOTAL BRUTO"
            for file in files:
                #  Open PDF and get the values
                text = extract_text(file.stream)
                number = extract_salary(text, value_01).replace(",", "")
                irpf = extract_irpf(text, value_02)
                gross = extract_gross(text, value_03)

                # Add files and values to db
                rows = db.execute(
                    "INSERT INTO files (id, fname, salary, gross, irpf) VALUES (?, ?, ?, ?, ?)",
                    session["user_id"], file.filename, float(number), gross, float(irpf)
                )

            flash("Files uploaded successfully!")
            return redirect("/")

    else:
        return render_template("upload.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""

    # Reached page via submit
    if request.method == "POST":

        # Check for username
        if not request.form.get("username"):
            return apology("must provide username", 400)

        # Check for password
        elif not request.form.get("password"):
            return apology("must provide password", 400)

        # Check for password confirmation
        elif not request.form.get("confirmation"):
            return apology("must provide password confirmation", 400)

        # Check for password mismatch
        elif request.form.get("password") != request.form.get("confirmation"):
            return apology("password and confirmation doesn't match", 400)

        # Check for user duplicates in db
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # If user in db exit with 403
        # If user not in db create table
        try:
            if len(rows) != 0:
                return apology("username is already in use", 400)

            else:
                rows = db.execute(
                    "INSERT INTO users (username, hash) VALUES (?, ?)",
                    request.form.get("username"), generate_password_hash(
                        request.form.get("password"))
                )

        except ValueError:
            return apology("something went wrong", 403)

        # Log the user in
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )
        session["user_id"] = rows[0]["id"]

        # Take user to uploads
        return render_template("upload.html")

    # Landed to register page
    else:
        return render_template("register.html")
