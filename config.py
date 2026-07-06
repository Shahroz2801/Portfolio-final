# ============================================================
#  config.py  -  All settings of the website live in this file
#
#  The real secret values are NOT written here anymore.
#  They are loaded from the ".env" file (local development)
#  or from Environment Variables (on Render).
# ============================================================
import os
from dotenv import load_dotenv

# Read the .env file that sits next to this file (if it exists).
# On Render there is no .env file — values come from the dashboard.
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# ---------- Database (TiDB Cloud) ----------
DB_HOST = os.environ.get("DB_HOST", "")
DB_PORT = int(os.environ.get("DB_PORT", "4000"))
DB_USER = os.environ.get("DB_USER", "")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
# Note: TiDB does not allow creating tables inside its protected "sys"
# schema, so the website automatically creates and uses this database:
DB_NAME = os.environ.get("DB_NAME", "portfolio_db")

# ---------- Flask ----------
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret-change-me")

# ---------- Admin ----------
# When this email logs in, the Admin Panel link appears
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "")

# ---------- Email verification ----------
# Brevo HTTPS API (recommended for Render — SMTP ports are blocked there).
# Get a free key at https://www.brevo.com (300 emails/day free).
BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")

# Gmail SMTP (works on your own PC; used when BREVO_API_KEY is empty)
MAIL_ENABLED = os.environ.get("MAIL_ENABLED", "False").lower() == "true"
MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
MAIL_PORT = int(os.environ.get("MAIL_PORT", "587"))
MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
MAIL_FROM_NAME = os.environ.get("MAIL_FROM_NAME", "Shahroz Ali Portfolio")

# Safety check: stop with a clear message if the database is not configured.
if not DB_HOST or not DB_USER or not DB_PASSWORD:
    raise RuntimeError(
        "Database settings are missing! Create a .env file (copy .env.example) "
        "or set the DB_HOST / DB_USER / DB_PASSWORD environment variables."
    )
