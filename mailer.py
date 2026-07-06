# ============================================================
#  mailer.py  -  Sends verification and password-reset emails
#
#  Two ways of sending, tried in this order:
#   1. Brevo HTTPS API  (works everywhere, including Render,
#      because it uses normal HTTPS instead of SMTP ports)
#   2. Gmail SMTP        (works on your own PC)
#  If neither is configured, the code is printed in the terminal.
# ============================================================
import json
import random
import smtplib
import urllib.request
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import config


def make_code():
    """Create a random 6-digit code."""
    return str(random.randint(100000, 999999))


def _email_html(name, code, title, intro, outro):
    return f"""
    <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;
                border:1px solid #e2e8f0;border-radius:10px;padding:30px">
        <h2 style="color:#2563eb">Hello {name},</h2>
        <p>{intro}</p>
        <p>Your {title} code is:</p>
        <p style="font-size:32px;letter-spacing:8px;font-weight:bold;
                  color:#2563eb;text-align:center">{code}</p>
        <p>{outro}</p>
        <p style="color:#64748b;font-size:13px">If you did not request this,
        you can safely ignore this email.</p>
    </div>
    """


def _send_via_brevo(to_email, name, subject, html):
    """Send through the Brevo HTTPS API (https://www.brevo.com)."""
    payload = {
        "sender": {"name": config.MAIL_FROM_NAME, "email": config.MAIL_USERNAME},
        "to": [{"email": to_email, "name": name}],
        "subject": subject,
        "htmlContent": html,
    }
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": config.BREVO_API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status not in (200, 201):
            raise RuntimeError(f"Brevo returned status {resp.status}")


def _send_via_gmail(to_email, subject, html):
    """Send through Gmail SMTP (needs an App Password)."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{config.MAIL_FROM_NAME} <{config.MAIL_USERNAME}>"
    msg["To"] = to_email
    msg.attach(MIMEText(html, "html"))

    with smtplib.SMTP(config.MAIL_SERVER, config.MAIL_PORT, timeout=15) as server:
        server.starttls()
        server.login(config.MAIL_USERNAME, config.MAIL_PASSWORD)
        server.sendmail(config.MAIL_USERNAME, to_email, msg.as_string())


def _send(to_email, name, subject, html, code, kind):
    """
    Try Brevo first, then Gmail. Returns True if a real email was
    sent, False if the code was only printed to the terminal.
    """
    if config.BREVO_API_KEY:
        _send_via_brevo(to_email, name, subject, html)
        return True

    if config.MAIL_ENABLED:
        _send_via_gmail(to_email, subject, html)
        return True

    print("=" * 55)
    print(f"  {kind.upper()} CODE for {to_email}:  {code}")
    print("  (Set BREVO_API_KEY or MAIL_ENABLED to send real emails)")
    print("=" * 55)
    return False


def send_verification_email(to_email, name, code):
    return _send(
        to_email, name,
        "Verify your email - Shahroz Ali Portfolio",
        _email_html(
            name, code, "verification",
            "Thank you for signing up on <b>Shahroz Ali's Portfolio</b>.",
            "Enter this code on the verification page to activate your account.",
        ),
        code, "email verification",
    )


def send_password_reset_email(to_email, name, code):
    return _send(
        to_email, name,
        "Reset your password - Shahroz Ali Portfolio",
        _email_html(
            name, code, "password reset",
            "We received a request to reset the password of your account "
            "on <b>Shahroz Ali's Portfolio</b>.",
            "Enter this code on the reset page together with your new password.",
        ),
        code, "password reset",
    )
