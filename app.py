"""RESTful-застосунок «Нотатки» (Flask + SQLite).

Лабораторні роботи 03–09 курсу «Основи програмної інженерії».

Запуск:
    python app.py
Сервер: http://127.0.0.1:5000
"""

import os
import sqlite3

from flask import Flask, g, jsonify, redirect, render_template_string, request, url_for

DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "notes.db"))

app = Flask(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

PAGE = """
<!doctype html>
<html lang="uk">
<head>
  <meta charset="utf-8">
  <title>Нотатки</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; }
    li { margin: .4rem 0; }
    form { display: flex; gap: .5rem; margin: 1rem 0; }
    input, textarea { font: inherit; padding: .4rem; }
    textarea { flex: 1; }
  </style>
</head>
<body>
  <h1>Нотатки</h1>
  <form method="post" action="/add">
    <input name="title" placeholder="Заголовок" required maxlength="120">
    <textarea name="body" placeholder="Текст нотатки"></textarea>
    <button type="submit">Додати</button>
  </form>
  <ul>
  {% for note in notes %}
    <li><strong>{{ note.title }}</strong> — {{ note.body }} <em>({{ note.created_at }})</em></li>
  {% else %}
    <li>Нотаток ще немає.</li>
  {% endfor %}
  </ul>
  <p><a href="/api/notes">REST API</a></p>
</body>
</html>
"""


def get_db():
    """Повертає з'єднання з базою даних для поточного запиту."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.executescript(SCHEMA)
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Закриває з'єднання після завершення запиту."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/")
def index():
    """Головна сторінка зі списком нотаток."""
    rows = get_db().execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
    return render_template_string(PAGE, notes=rows)


@app.post("/add")
def add_note():
    """Форма додавання нотатки (HTML)."""
    title = (request.form.get("title") or "").strip()
    body = (request.form.get("body") or "").strip()
    if not title:
        return "Заголовок обов'язковий", 400
    db = get_db()
    db.execute("INSERT INTO notes (title, body) VALUES (?, ?)", (title, body))
    db.commit()
    return redirect(url_for("index"))


@app.get("/api/notes")
def api_list():
    """Список усіх нотаток у форматі JSON."""
    rows = get_db().execute("SELECT * FROM notes ORDER BY id").fetchall()
    return jsonify([dict(row) for row in rows])


@app.get("/healthz")
def healthz():
    """Перевірка доступності застосунку для Docker і Cloudflare Tunnel."""
    return jsonify({"status": "ok"})


@app.get("/api/notes/<int:note_id>")
def api_get(note_id):
    """Отримання однієї нотатки за ідентифікатором."""
    row = get_db().execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))


@app.post("/api/notes")
def api_create():
    """Створення нотатки через JSON."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    body = (data.get("body") or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 422
    if len(title) > 120:
        return jsonify({"error": "title is too long"}), 422
    db = get_db()
    cursor = db.execute("INSERT INTO notes (title, body) VALUES (?, ?)", (title, body))
    db.commit()
    row = db.execute("SELECT * FROM notes WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


@app.put("/api/notes/<int:note_id>")
def api_update(note_id):
    """Оновлення нотатки через JSON."""
    data = request.get_json(silent=True) or {}
    db = get_db()
    row = db.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404
    title = (data.get("title", row["title"]) or "").strip()
    body = (data.get("body", row["body"]) or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 422
    db.execute("UPDATE notes SET title = ?, body = ? WHERE id = ?", (title, body, note_id))
    db.commit()
    updated = db.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    return jsonify(dict(updated))


@app.delete("/api/notes/<int:note_id>")
def api_delete(note_id):
    """Видалення нотатки."""
    db = get_db()
    cursor = db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    db.commit()
    if cursor.rowcount == 0:
        return jsonify({"error": "not found"}), 404
    return "", 204


@app.errorhandler(404)
def not_found(error):
    """Обробка невідомих маршрутів."""
    return jsonify({"error": "not found"}), 404


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))

    try:
        from waitress import serve
    except ImportError:
        app.run(host=host, port=port, debug=False)
    else:
        serve(app, host=host, port=port)
