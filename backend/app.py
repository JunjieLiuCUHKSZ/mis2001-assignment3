"""Notes web app: Flask backend with SQLite persistence."""

import os
import sqlite3
from contextlib import contextmanager

from flask import Flask, Response, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "database"))
DATABASE_PATH = os.path.join(DATABASE_DIR, "app.db")
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")


@contextmanager
def database():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    os.makedirs(DATABASE_DIR, exist_ok=True)
    with database() as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT)"
        )


init_db()


@app.after_request
def add_cors_headers(response: Response) -> Response:
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/")
def serve_index():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.isfile(index_path):
        return send_from_directory(FRONTEND_DIR, "index.html")
    return jsonify({"status": "backend running", "api": "/api/notes"})


@app.route("/api/notes", methods=["GET"])
def list_notes():
    with database() as connection:
        rows = connection.execute("SELECT id, text FROM notes ORDER BY id").fetchall()
    return jsonify([{"id": row["id"], "text": row["text"]} for row in rows])


@app.route("/api/notes", methods=["POST"])
def add_note():
    payload = request.get_json(silent=True) or {}
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "text must not be empty"}), 400

    text = text.strip()
    with database() as connection:
        cursor = connection.execute("INSERT INTO notes (text) VALUES (?)", (text,))
        note_id = cursor.lastrowid
    return jsonify({"id": note_id, "text": text}), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
