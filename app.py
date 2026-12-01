
from flask import Flask, request, redirect, render_template
import sqlite3
import string
import random

app = Flask(__name__)

DATABASE = "urls.db"


# Create the database and table
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT NOT NULL,
            short_code TEXT UNIQUE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Generate a unique short code
def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=length))


# Home page
@app.route("/", methods=["GET", "POST"])
def home():
    short_url = None
    error = None

    if request.method == "POST":
        original_url = request.form.get("url", "").strip()

        if not original_url:
            error = "Please enter a URL."

        elif not (original_url.startswith("http://") or
                  original_url.startswith("https://")):
            error = "URL must start with http:// or https://"

        else:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()

            # Check whether URL already exists
            cursor.execute(
                "SELECT short_code FROM urls WHERE original_url = ?",
                (original_url,)
            )
            result = cursor.fetchone()

            if result:
                short_code = result[0]
            else:
                # Create a unique code
                while True:
                    short_code = generate_short_code()
                    cursor.execute(
                        "SELECT id FROM urls WHERE short_code = ?",
                        (short_code,)
                    )
                    if cursor.fetchone() is None:
                        break

                cursor.execute(
                    "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
                    (original_url, short_code)
                )
                conn.commit()

            conn.close()
            short_url = request.host_url + short_code

    return render_template("index.html", short_url=short_url, error=error)


# Redirect short URL to original URL
@app.route("/<short_code>")
def redirect_url(short_code):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT original_url FROM urls WHERE short_code = ?",
        (short_code,)
    )
    result = cursor.fetchone()

    conn.close()

    if result:
        return redirect(result[0])

    return "Short URL not found!", 404


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
