"""
CodeAlpha Backend Development - Task 1: Simple URL Shortener
Stack: Flask + SQLite

Run:
    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000/
"""

from flask import Flask, request, redirect, jsonify, render_template
import sqlite3
import string
import random
import os

app = Flask(__name__)
DB_NAME = "urls.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE NOT NULL,
            original_url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            clicks INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    while True:
        code = "".join(random.choice(chars) for _ in range(length))
        conn = get_db()
        existing = conn.execute(
            "SELECT id FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        conn.close()
        if not existing:
            return code


# ---------- Frontend (optional) ----------

@app.route("/")
def home():
    return render_template("index.html")


# ---------- API ----------

@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json(silent=True) or request.form
    original_url = data.get("url")

    if not original_url:
        return jsonify({"error": "URL is required"}), 400

    if not (original_url.startswith("http://") or original_url.startswith("https://")):
        original_url = "https://" + original_url

    # Check if this URL was already shortened
    conn = get_db()
    existing = conn.execute(
        "SELECT short_code FROM urls WHERE original_url = ?", (original_url,)
    ).fetchone()

    if existing:
        short_code = existing["short_code"]
    else:
        short_code = generate_short_code()
        conn.execute(
            "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
            (short_code, original_url),
        )
        conn.commit()

    conn.close()

    short_url = request.host_url + short_code
    return jsonify({
        "original_url": original_url,
        "short_code": short_code,
        "short_url": short_url
    }), 201


@app.route("/api/urls", methods=["GET"])
def list_urls():
    conn = get_db()
    rows = conn.execute("SELECT * FROM urls ORDER BY id DESC").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/api/stats/<short_code>", methods=["GET"])
def url_stats(short_code):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM urls WHERE short_code = ?", (short_code,)
    ).fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Short code not found"}), 404

    return jsonify(dict(row))


# ---------- Redirect ----------

@app.route("/<short_code>")
def redirect_to_url(short_code):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM urls WHERE short_code = ?", (short_code,)
    ).fetchone()

    if not row:
        return jsonify({"error": "Short URL not found"}), 404

    conn.execute(
        "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,)
    )
    conn.commit()
    conn.close()

    return redirect(row["original_url"])


init_db()  # runs on import too, so gunicorn/production servers create the table

if __name__ == "__main__":
    app.run(debug=True)
