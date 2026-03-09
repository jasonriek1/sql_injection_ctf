import os
import re
import sqlite3
from pathlib import Path

from flask import Flask, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ctf.db"

FLAG1 = os.getenv("FLAG_STAGE1", "flag{stage1_admin_login_success}")
FLAG2 = os.getenv("FLAG_STAGE2", "flag{stage2_filter_bypass_success}")

app = Flask(__name__)


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users_stage1 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users_stage2 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """
    )

    cur.execute("DELETE FROM users_stage1")
    cur.execute("DELETE FROM users_stage2")

    cur.executemany(
        "INSERT INTO users_stage1 (username, password) VALUES (?, ?)",
        [
            ("admin", "t0p_secret_admin_pw"),
            ("guest", "guest123"),
            ("player", "ctf_player_pw"),
        ],
    )

    cur.executemany(
        "INSERT INTO users_stage2 (username, password) VALUES (?, ?)",
        [
            ("admin", "st4ge2_ultra_admin_pw"),
            ("guest", "hello_guest"),
            ("player", "hello_player"),
        ],
    )

    conn.commit()
    conn.close()


# Intentionally weak blacklist-style filtering for stage 2.
# It blocks very common payloads but is still bypassable.
def stage2_guard(raw: str) -> tuple[bool, str]:
    blocked = [
        r"--",
        r";",
        r"\bor\b\s+1=1",
        r"\bunion\b\s+\bselect\b",
        r"\bdrop\b\s+\btable\b",
    ]

    value = raw.strip()
    lower = value.lower()
    for pattern in blocked:
        if re.search(pattern, lower):
            return False, f"Input blocked by filter rule: {pattern}"
    return True, value


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/reset")
def reset_db():
    init_db()
    return "Database reset complete."


@app.route("/stage1", methods=["GET", "POST"])
def stage1():
    message = None
    debug_query = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # Deliberate SQL injection vulnerability for CTF stage 1.
        query = (
            "SELECT id, username FROM users_stage1 "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        debug_query = query

        conn = get_conn()
        row = conn.execute(query).fetchone()
        conn.close()

        if row:
            if row["username"] == "admin":
                message = f"Welcome admin. Stage 1 flag: {FLAG1}"
            else:
                message = f"Logged in as {row['username']}. Admin account required for flag."
        else:
            message = "Login failed."

    return render_template(
        "stage1.html",
        message=message,
        debug_query=debug_query,
    )


@app.route("/stage2", methods=["GET", "POST"])
def stage2():
    message = None
    debug_query = None

    if request.method == "POST":
        username_raw = request.form.get("username", "")
        password_raw = request.form.get("password", "")

        username_ok, username = stage2_guard(username_raw)
        password_ok, password = stage2_guard(password_raw)

        if not username_ok or not password_ok:
            reason = username if not username_ok else password
            message = f"Request blocked. {reason}"
            return render_template("stage2.html", message=message, debug_query=debug_query)

        # Still intentionally vulnerable: raw string formatting remains.
        query = (
            "SELECT id, username FROM users_stage2 "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        debug_query = query

        conn = get_conn()
        row = conn.execute(query).fetchone()
        conn.close()

        if row:
            if row["username"] == "admin":
                message = f"Welcome admin. Stage 2 flag: {FLAG2}"
            else:
                message = f"Logged in as {row['username']}. Admin account required for flag."
        else:
            message = "Login failed."

    return render_template(
        "stage2.html",
        message=message,
        debug_query=debug_query,
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
