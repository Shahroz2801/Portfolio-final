# Shahroz Ali — Portfolio Website

A full-stack portfolio website built with **HTML, CSS, JavaScript and Python (Flask)**,
connected to a **TiDB Cloud (MySQL) database**.

## Features
- Modern responsive portfolio (hero, about, skills, projects) using `Shahroz.jpeg`
- Sign up form asking **name, gender, email, password, city and profession**
- **Email verification** with a 6-digit code before the account activates
- Login / logout with securely hashed passwords
- **Contact form that requires login** — messages are saved to the database
- **Admin panel** that only appears when you login with the admin email
  (`shahrozali.f105@gmail.com`) — view/delete all users and messages

## File structure (everything separated & linked)
```
Portfolio/
├── app.py              # Python — Flask routes (pages, login, admin...)
├── config.py           # Python — database, admin & email settings
├── database.py         # Python — TiDB connection + all SQL queries
├── mailer.py           # Python — sends the verification code email
├── requirements.txt
├── templates/          # HTML files
│   ├── base.html       # shared navbar/footer, loads the CSS & JS
│   ├── index.html      # portfolio home page
│   ├── signup.html
│   ├── login.html
│   ├── verify.html     # enter the 6-digit code
│   ├── contact.html    # login required
│   └── admin.html      # admin only
└── static/
    ├── css/style.css   # all styles
    ├── js/main.js      # all JavaScript
    └── images/Shahroz.jpeg
```

## How to run
```
pip install -r requirements.txt
python app.py
```
Then open **http://127.0.0.1:5000** in your browser.

## Email verification setup
By default `MAIL_ENABLED = False` in `config.py`, so the verification code is
**printed in the terminal** where the server runs (easy for testing).

To send real emails: create a Gmail **App Password**
(Google Account → Security → 2-Step Verification → App Passwords),
then in `config.py` set:
```python
MAIL_ENABLED = True
MAIL_USERNAME = "your-gmail@gmail.com"
MAIL_PASSWORD = "your-16-char-app-password"
```

## Admin panel
Sign up with **shahrozali.f105@gmail.com**, verify the email code, and login —
the red **Admin Panel** link will appear in the navbar.

## Deploying on Render
1. Push this folder to a GitHub repository.
2. On https://render.com create a **New → Web Service** and connect the repo.
3. Settings: Build Command `pip install -r requirements.txt`, Start Command `gunicorn app:app`, plan Free.
4. In the **Environment** tab add these variables with your real values
   (never commit them to GitHub): `DB_HOST`, `DB_PORT`, `DB_USER`,
   `DB_PASSWORD`, `DB_NAME`, `SECRET_KEY`, `ADMIN_EMAIL`,
   `MAIL_ENABLED=True`, `MAIL_USERNAME`, `MAIL_PASSWORD`.
5. Deploy — the app creates its database tables automatically on first start.

Note: on the free plan the site sleeps after ~15 minutes without visitors,
so the first visit afterwards takes about a minute to wake up.

## Database note
TiDB does not allow creating tables in its protected `sys` schema, so the app
automatically creates and uses a database named **`portfolio_db`** with two
tables: `portfolio_users` and `portfolio_messages`.
