"""Unit та integration тести застосунку «Нотатки».

Запуск:
    python -m unittest -v tests_app.py
"""

import os
import tempfile
import unittest

# Тимчасова база даних для тестів (до імпорту застосунку)
TMP_DB = os.path.join(tempfile.gettempdir(), "notes_test.db")
if os.path.exists(TMP_DB):
    os.remove(TMP_DB)
os.environ["DB_PATH"] = TMP_DB

from app import app  # noqa: E402


class NotesApiTest(unittest.TestCase):
    """Перевірка REST API нотаток."""

    def setUp(self):
        self.client = app.test_client()
        # очищення таблиці між тестами
        with app.app_context():
            from app import get_db
            db = get_db()
            db.execute("DELETE FROM notes")
            db.commit()

    def test_empty_list(self):
        response = self.client.get("/api/notes")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_create_and_get(self):
        response = self.client.post("/api/notes", json={"title": "Тест", "body": "Текст"})
        self.assertEqual(response.status_code, 201)
        note = response.get_json()
        self.assertEqual(note["title"], "Тест")

        response = self.client.get(f"/api/notes/{note['id']}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["body"], "Текст")

    def test_create_without_title(self):
        response = self.client.post("/api/notes", json={"body": "без заголовка"})
        self.assertEqual(response.status_code, 422)

    def test_update(self):
        note = self.client.post("/api/notes", json={"title": "Було"}).get_json()
        response = self.client.put(f"/api/notes/{note['id']}", json={"title": "Стало"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["title"], "Стало")

    def test_update_missing(self):
        response = self.client.put("/api/notes/9999", json={"title": "x"})
        self.assertEqual(response.status_code, 404)

    def test_delete(self):
        note = self.client.post("/api/notes", json={"title": "Видалити"}).get_json()
        response = self.client.delete(f"/api/notes/{note['id']}")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.get(f"/api/notes/{note['id']}").status_code, 404)

    def test_html_page(self):
        self.client.post("/add", data={"title": "Сторінка", "body": "HTML"})
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Нотатки", response.get_data(as_text=True))

    def test_healthcheck(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_unknown_route(self):
        response = self.client.get("/api/unknown")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
