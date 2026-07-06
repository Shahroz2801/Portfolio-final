# ============================================================
#  app.py  -  Main Flask application (Python backend)
#  Run with:  python app.py   ->  http://127.0.0.1:5000
# ============================================================
from functools import wraps

from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash)
from werkzeug.security import generate_password_hash, check_password_hash

import config
import database
import mailer

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


# ---------------- Small helpers ----------------

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first to use this page.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("user_email") != config.ADMIN_EMAIL:
            flash("Admin access only.", "error")
            return redirect(url_for("index"))
        return view(*args, **kwargs)
    return wrapped


def is_admin():
    return session.get("user_email") == config.ADMIN_EMAIL


def try_send_code(email, name, code):
    """
    Send the verification email but never crash the website if the
    email service fails — show a friendly message instead. The real
    error is printed to the server logs. Returns True/False/None:
    True = sent, False = printed to terminal, None = sending failed.
    """
    try:
        return mailer.send_verification_email(email, name, code)
    except Exception as exc:
        import traceback
        print("!! EMAIL SENDING FAILED:", exc)
        traceback.print_exc()
        print(f"!! The verification code for {email} is: {code}")
        return None


@app.context_processor
def inject_globals():
    """Values available inside every HTML template."""
    return {
        "logged_in": "user_id" in session,
        "user_name": session.get("user_name"),
        "is_admin": is_admin(),
    }


# ---------------- Public pages ----------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sw.js")
def service_worker():
    """Serve the service worker from the site root so the installable
    app (PWA) can control every page of the website."""
    response = app.send_static_file("js/sw.js")
    response.headers["Content-Type"] = "application/javascript"
    return response


@app.route("/health")
def health():
    """Diagnostic page: shows whether the database and the email
    service are reachable from this server (no secrets shown)."""
    results = {}

    # --- database check ---
    try:
        conn = database.get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        conn.close()
        results["database"] = "OK - connected"
    except Exception as exc:
        results["database"] = f"FAILED - {type(exc).__name__}: {exc}"

    # --- email check ---
    if config.BREVO_API_KEY:
        try:
            import urllib.request
            req = urllib.request.Request(
                "https://api.brevo.com/v3/account",
                headers={"api-key": config.BREVO_API_KEY},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp.read()
            results["email"] = "OK - Brevo API key works"
        except Exception as exc:
            results["email"] = f"FAILED - Brevo: {type(exc).__name__}: {exc}"
    elif not config.MAIL_ENABLED:
        results["email"] = "DISABLED (no BREVO_API_KEY and MAIL_ENABLED is not True)"
    else:
        try:
            import smtplib
            with smtplib.SMTP(config.MAIL_SERVER, config.MAIL_PORT, timeout=10) as s:
                s.starttls()
                s.login(config.MAIL_USERNAME, config.MAIL_PASSWORD)
            results["email"] = "OK - Gmail login works"
        except Exception as exc:
            results["email"] = f"FAILED - Gmail: {type(exc).__name__}: {exc}"

    # --- environment variables present? (names only, never values) ---
    import os
    missing = [n for n in ("DB_HOST", "DB_USER", "DB_PASSWORD",
                           "ADMIN_EMAIL", "MAIL_USERNAME", "MAIL_PASSWORD")
               if not os.environ.get(n)]
    results["missing_variables"] = ", ".join(missing) if missing else "none - all set"

    status = 200 if "FAILED" not in str(results) else 500
    body = "".join(f"<p><b>{k}:</b> {v}</p>" for k, v in results.items())
    return f"<h2>Website Health Check</h2>{body}", status


# ---------------- Sign up + email verification ----------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        gender = request.form.get("gender", "")
        city = request.form.get("city", "").strip()
        profession = request.form.get("profession", "").strip()

        if not all([name, email, password, gender, city, profession]):
            flash("Please fill in all the fields.", "error")
            return render_template("signup.html")

        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("signup.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("signup.html")

        if database.get_user_by_email(email):
            flash("This email is already registered. Please login.", "error")
            return redirect(url_for("login"))

        code = mailer.make_code()
        database.create_user(
            name, email, generate_password_hash(password),
            gender, city, profession, code,
        )
        sent = try_send_code(email, name, code)
        if sent:
            flash("Account created! A verification code was sent to your email.", "success")
        elif sent is False:
            flash("Account created! Check the server terminal for your verification code.", "success")
        else:
            flash("Account created, but the verification email could not be sent. "
                  "Use the Resend code button in a moment or contact the site owner.", "error")
        return redirect(url_for("verify", email=email))

    return render_template("signup.html")


@app.route("/verify", methods=["GET", "POST"])
def verify():
    email = request.args.get("email", "") or request.form.get("email", "")
    if request.method == "POST":
        code = request.form.get("code", "").strip()
        if database.verify_user(email.lower(), code):
            flash("Email verified successfully! You can now login.", "success")
            return redirect(url_for("login"))
        flash("Wrong verification code. Please try again.", "error")
    return render_template("verify.html", email=email)


@app.route("/resend-code", methods=["POST"])
def resend_code():
    email = request.form.get("email", "").strip().lower()
    user = database.get_user_by_email(email)
    if user and not user["is_verified"]:
        code = mailer.make_code()
        database.set_new_code(email, code)
        if try_send_code(email, user["name"], code) is None:
            flash("Sorry, the verification email could not be sent right now.", "error")
        else:
            flash("A new verification code has been sent.", "success")
    else:
        flash("This account does not need verification.", "error")
    return redirect(url_for("verify", email=email))


# ---------------- Login / Logout ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = database.get_user_by_email(email)
        if not user or not check_password_hash(user["password"], password):
            flash("Invalid email or password.", "error")
            return render_template("login.html")

        if not user["is_verified"]:
            code = mailer.make_code()
            database.set_new_code(email, code)
            try_send_code(email, user["name"], code)
            flash("Please verify your email first. A new code was sent.", "error")
            return redirect(url_for("verify", email=email))

        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["user_email"] = user["email"]
        flash(f"Welcome back, {user['name']}!", "success")
        if is_admin():
            return redirect(url_for("admin"))
        return redirect(url_for("index"))

    return render_template("login.html")


# ---------------- Forgot / reset password ----------------

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        if not email:
            flash("Please enter your email address.", "error")
            return render_template("forgot.html")

        user = database.get_user_by_email(email)
        if user:
            code = mailer.make_code()
            database.set_reset_code(email, code)
            try:
                mailer.send_password_reset_email(email, user["name"], code)
            except Exception as exc:
                import traceback
                print("!! RESET EMAIL FAILED:", exc)
                traceback.print_exc()
                print(f"!! The reset code for {email} is: {code}")

        # Same message whether the email exists or not, so nobody can
        # use this page to discover which emails are registered.
        flash("If this email is registered, a reset code has been sent to it.", "success")
        return redirect(url_for("reset_password", email=email))

    return render_template("forgot.html")


@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    email = request.args.get("email", "") or request.form.get("email", "")
    if request.method == "POST":
        code = request.form.get("code", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        elif database.reset_password(email.lower(), code,
                                     generate_password_hash(password)):
            flash("Password changed successfully! You can now login.", "success")
            return redirect(url_for("login"))
        else:
            flash("Wrong reset code. Please try again.", "error")

    return render_template("reset.html", email=email)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


# ---------------- Contact (login required) ----------------

@app.route("/contact", methods=["GET", "POST"])
@login_required
def contact():
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if not subject or not message:
            flash("Please write a subject and a message.", "error")
            return render_template("contact.html")
        database.save_message(
            session["user_id"], session["user_name"],
            session["user_email"], subject, message,
        )
        flash("Your message has been sent to Shahroz. Thank you!", "success")
        return redirect(url_for("index"))
    return render_template("contact.html")


# ---------------- Admin panel ----------------

@app.route("/admin")
@login_required
@admin_required
def admin():
    users = database.get_all_users()
    messages = database.get_all_messages()
    return render_template("admin.html", users=users, messages=messages)


@app.route("/admin/delete-message/<int:message_id>", methods=["POST"])
@login_required
@admin_required
def admin_delete_message(message_id):
    database.delete_message(message_id)
    flash("Message deleted.", "success")
    return redirect(url_for("admin"))


@app.route("/admin/delete-user/<int:user_id>", methods=["POST"])
@login_required
@admin_required
def admin_delete_user(user_id):
    database.delete_user(user_id)
    flash("User deleted.", "success")
    return redirect(url_for("admin"))


# ---------------- Start ----------------

# Prepare the database tables. This runs both locally (python app.py)
# and on Render (where gunicorn imports this file and never runs __main__).
print("Connecting to TiDB Cloud and preparing tables...")
database.init_db()
print("Database ready.")

if __name__ == "__main__":
    # Local development server. On Render the site is started with:
    #   gunicorn app:app
    import os
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting website at http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
