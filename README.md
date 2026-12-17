# Notes — навчальний вебпроєкт (ОПІ, ІПЗ-22)

RESTful-застосунок «Нотатки» на Flask + SQLite, створений у межах лабораторних
робіт 01–09 курсу «Основи програмної інженерії».

**Автор:** Рудковський Сергій, група ІПЗ-22.

## Можливості

- створення, перегляд, редагування та видалення нотаток (CRUD);
- HTML-інтерфейс на головній сторінці;
- REST API з JSON та коректними HTTP-кодами (200, 201, 204, 404, 422);
- валідація вхідних даних (обов'язковий заголовок, обмеження довжини);
- зберігання у SQLite (файл `notes.db`, шлях можна змінити через `DB_PATH`);
- unit та integration тести (`unittest`);
- контейнеризація через Docker.
- публічний доступ через Cloudflare Tunnel без відкриття порту на роутері.

## Структура

```
app.py            — застосунок Flask (маршрути HTML та REST API)
tests_app.py      — unit/integration тести
requirements.txt  — залежності
Dockerfile        — образ для запуску
docker-compose.yml — застосунок і Cloudflare Tunnel
scripts/          — запуск швидкого тунелю
cloudflared/      — безпечний приклад конфігурації тунелю
.gitignore        — службові файли
README.md         — цей файл
CHANGELOG.md      — історія змін
lab02-report.md   — звіт до лабораторної роботи 02
```

## Встановлення та запуск

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Застосунок буде доступний за адресою http://127.0.0.1:5000

## Cloudflare Tunnel

### Швидкий публічний URL

Цей режим не потребує акаунта Cloudflare, але URL тимчасовий і працює,
доки запущено команду тунелю.

1. Встановіть `cloudflared`.
2. Запустіть застосунок і тунель:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-quick-tunnel.ps1
```

У консолі з'явиться адреса `https://*.trycloudflare.com`, доступна з
будь-якої точки світу. Вікно не можна закривати.

Або через Docker:

```bash
docker compose --profile quick up --build
```

### Постійний URL

Для адреси, яка зберігається після перезапуску, потрібні акаунт Cloudflare
і домен, доданий до цього акаунта.

1. У Cloudflare Dashboard створіть Tunnel і скопіюйте його token.
2. Створіть локальний файл `.env` на основі `.env.example` і вставте token.
3. У налаштуваннях тунелю додайте Public Hostname, а сервісом вкажіть
   `http://app:5000`.
4. Запустіть:

```bash
docker compose --profile cloudflare up -d --build
```

Перевірити стан і журнал тунелю:

```bash
docker compose ps
docker compose logs -f cloudflared
```

Token і файли облікових даних не зберігаються в репозиторії. Для локального
іменованого тунелю використовуйте шаблон `cloudflared/config.yml.example`.

## REST API

| Метод | Маршрут | Опис | Коди |
|-------|---------|------|------|
| GET | `/api/notes` | список нотаток | 200 |
| GET | `/api/notes/<id>` | одна нотатка | 200, 404 |
| POST | `/api/notes` | створити нотатку | 201, 422 |
| PUT | `/api/notes/<id>` | оновити нотатку | 200, 404, 422 |
| DELETE | `/api/notes/<id>` | видалити нотатку | 204, 404 |

Приклад:

```bash
curl -X POST http://127.0.0.1:5000/api/notes \
     -H "Content-Type: application/json" \
     -d "{\"title\":\"Перша нотатка\",\"body\":\"Текст\"}"
```

## Тестування

```bash
python -m unittest -v tests_app.py
```

Тести перевіряють створення, читання, оновлення, видалення, валідацію,
HTML-сторінку та обробку невідомих маршрутів.

## Docker

```bash
docker build -t notes-app .
docker run -p 5000:5000 -v notes-data:/data notes-app
```

## Відповідність лабораторним роботам

| Лабораторна | Що реалізовано |
|-------------|----------------|
| 01 | аналіз CSV-даних мовою Python (окремий звіт) |
| 02 | Git workflow, README, .gitignore, звіт `lab02-report.md` |
| 03 | базовий вебпроєкт на Flask (маршрути, HTML-сторінка) |
| 04 | база даних SQLite, схема таблиці `notes` |
| 05 | REST API з документацією (таблиця вище) |
| 06 | інтеграція фронтенду з API, обробка помилок (422/404) |
| 07 | unit та integration тести (`tests_app.py`) |
| 08 | контейнеризація (`Dockerfile`) |
| 09 | завершення проєкту: README, CHANGELOG, Cloudflare Tunnel |

## Ліцензія

Навчальний проєкт, вільно використовується в освітніх цілях.
