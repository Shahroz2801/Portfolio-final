# ============================================================
#  database.py  -  Connection to TiDB Cloud + table creation
# ============================================================
import pymysql
import certifi
import config


def get_connection(with_database=True):
    """Open a new secure (TLS) connection to the TiDB Cloud database."""
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME if with_database else None,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        ssl={"ca": certifi.where()},
        autocommit=True,
    )


def init_db():
    """Create the database + tables the website needs (runs once at startup)."""
    conn = get_connection(with_database=False)
    try:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
    finally:
        conn.close()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS portfolio_users (
                    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
                    name        VARCHAR(100)  NOT NULL,
                    email       VARCHAR(190)  NOT NULL UNIQUE,
                    password    VARCHAR(255)  NOT NULL,
                    gender      VARCHAR(20)   NOT NULL,
                    city        VARCHAR(100)  NOT NULL,
                    profession  VARCHAR(150)  NOT NULL,
                    is_verified TINYINT       NOT NULL DEFAULT 0,
                    verify_code VARCHAR(10),
                    reset_code  VARCHAR(10),
                    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # For databases created before the forgot-password feature:
            cur.execute(
                "ALTER TABLE portfolio_users ADD COLUMN IF NOT EXISTS reset_code VARCHAR(10)"
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS portfolio_messages (
                    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
                    user_id    BIGINT       NOT NULL,
                    name       VARCHAR(100) NOT NULL,
                    email      VARCHAR(190) NOT NULL,
                    subject    VARCHAR(200) NOT NULL,
                    message    TEXT         NOT NULL,
                    created_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
    finally:
        conn.close()


# ---------------- User helpers ----------------

def create_user(name, email, password_hash, gender, city, profession, code):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO portfolio_users
                   (name, email, password, gender, city, profession, verify_code)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (name, email, password_hash, gender, city, profession, code),
            )
    finally:
        conn.close()


def get_user_by_email(email):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM portfolio_users WHERE email = %s", (email,))
            return cur.fetchone()
    finally:
        conn.close()


def verify_user(email, code):
    """Return True and mark verified if the code matches."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM portfolio_users WHERE email = %s AND verify_code = %s",
                (email, code),
            )
            row = cur.fetchone()
            if not row:
                return False
            cur.execute(
                "UPDATE portfolio_users SET is_verified = 1, verify_code = NULL WHERE id = %s",
                (row["id"],),
            )
            return True
    finally:
        conn.close()


def set_new_code(email, code):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE portfolio_users SET verify_code = %s WHERE email = %s",
                (code, email),
            )
    finally:
        conn.close()


def get_all_users():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id, name, email, gender, city, profession,
                          is_verified, created_at
                   FROM portfolio_users ORDER BY created_at DESC"""
            )
            return cur.fetchall()
    finally:
        conn.close()


def delete_user(user_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM portfolio_users WHERE id = %s", (user_id,))
    finally:
        conn.close()


def set_reset_code(email, code):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE portfolio_users SET reset_code = %s WHERE email = %s",
                (code, email),
            )
    finally:
        conn.close()


def reset_password(email, code, new_password_hash):
    """Change the password if the reset code matches. Returns True/False."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id FROM portfolio_users
                   WHERE email = %s AND reset_code = %s AND reset_code IS NOT NULL""",
                (email, code),
            )
            row = cur.fetchone()
            if not row:
                return False
            cur.execute(
                "UPDATE portfolio_users SET password = %s, reset_code = NULL WHERE id = %s",
                (new_password_hash, row["id"]),
            )
            return True
    finally:
        conn.close()


# ---------------- Message helpers ----------------

def save_message(user_id, name, email, subject, message):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO portfolio_messages (user_id, name, email, subject, message)
                   VALUES (%s, %s, %s, %s, %s)""",
                (user_id, name, email, subject, message),
            )
    finally:
        conn.close()


def get_all_messages():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM portfolio_messages ORDER BY created_at DESC")
            return cur.fetchall()
    finally:
        conn.close()


def delete_message(message_id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM portfolio_messages WHERE id = %s", (message_id,))
    finally:
        conn.close()
