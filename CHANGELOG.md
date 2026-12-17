# Changelog

## [1.1.0] — 2026-12-17

### Added
- Cloudflare Tunnel через Docker Compose для стабільного глобального доступу.
- Швидкий Cloudflare Tunnel без акаунта для демонстрації.
- Health-check `/healthz` і production-сервер Waitress.
- Інструкції для локального та Docker-запуску тунелю.

## [1.0.0] — 2026-12-12

### Added
- Flask-застосунок «Нотатки» з HTML-інтерфейсом.
- REST API: список, отримання, створення, оновлення та видалення нотаток.
- Зберігання даних у SQLite.
- Валідація вхідних даних і обробка помилок (404, 422).
- Unit та integration тести (`tests_app.py`).
- Dockerfile для контейнеризації.
- README з інструкціями та описом API.
