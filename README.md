# Atomic Habits Tracker (Бэкенд-часть SPA)

Бэкенд-сервис для трекера полезных привычек по мотивам книги Джеймса Клира **«Атомные привычки»**.
Стек: **Django, Django REST Framework, PostgreSQL, Redis, Celery, Celery Beat, Nginx, Docker Compose, Poetry**.

---

## Архитектура контейнеров
Проект разбит на 6 изолированных сервисов в `docker-compose.yml`:
1. **`db`** — база данных `PostgreSQL 16`.
2. **`redis`** — брокер сообщений `Redis 7`.
3. **`web`** — Django REST API (автоматически применяет миграции и собирает статику при старте).
4. **`celery_worker`** — обработчик фоновых задач (отправка уведомлений в Telegram).
5. **`celery_beat`** — планировщик периодических задач (`django-celery-beat`).
6. **`nginx`** — reverse-proxy сервер, принимающий запросы на порт `80` и раздающий статические файлы.

---

## Локальный запуск (одной командой через Docker Compose)

### Требования
* Установленный **Docker** и **Docker Compose** (Docker Desktop на Windows/macOS).

### Шаги запуска
1. Клонируйте репозиторий и перейдите в папку проекта:
```bash
git clone https://github.com/dmitryshvarev/atomic_habits.git
cd atomic_habits
```

2. Создайте файл `.env` на основе `.env.example`:
```bash
cp .env.example .env
```
*(Для Windows PowerShell: `copy .env.example .env`)*. Обязательно укажите ваш `TELEGRAM_BOT_TOKEN`.

3. Соберите и запустите все контейнеры одной командой:
```bash
docker compose up -d --build
```

4. Создайте суперпользователя (опционально, для доступа в админку):
```bash
docker compose exec web python manage.py createsuperuser
```

5. Проверьте работу сервисов в браузере:
* **Swagger UI:** `http://127.0.0`
* **Redoc:** `http://127.0.0`
* **Админ-панель:** `http://127.0.0`

Для остановки всех контейнеров выполните:
```bash
docker compose down
```

---

## Локальный запуск без Docker (Windows + Poetry)

1. Установите зависимости и сгенерируйте `poetry.lock`:
```powershell
poetry install
```
2. В файле `.env` установите `DB_HOST=127.0.0.1` и `CELERY_BROKER_URL=redis://127.0.0.1:6379/0`.
3. Запустите сервер, воркер и планировщик в разных окнах терминала:
```powershell
poetry run python manage.py migrate
poetry run python manage.py runserver
poetry run celery -A config worker --loglevel=info --pool=solo
poetry run celery -A config beat --loglevel=info
```

---

## Настройка CI/CD и автоматический деплой на сервер

В репозитории настроен пайплайн **GitHub Actions** (`.github/workflows/ci-cd.yml`), который при каждом `push` в ветку `main`:
1. Проверяет стиль кода линтером `ruff` и запускает юнит-тесты с подсчетом `coverage`.
2. Проверяет корректность сборки Docker-образов `web` и `nginx`.
3. Подключается по SSH к удаленному серверу, загружает актуальный код и перезапускает сервисы через `docker compose up -d --build`.

### Подготовка удаленного сервера
1. Установите Docker на сервер:
```bash
curl -fsSL https://docker.com | sh
sudo usermod -aG docker \$USER
```
2. Создайте рабочую директорию и файл `.env` с продакшн-переменными (`ALLOWED_HOSTS`, `SECRET_KEY`, `DB_PASSWORD`, `TELEGRAM_BOT_TOKEN`):
```bash
mkdir -p ~/atomic_habits
nano ~/atomic_habits/.env
```
3. Добавьте публичный SSH-ключ в `~/.ssh/authorized_keys` на сервере.
4. В настройках GitHub-репозитория (**Settings → Secrets and variables → Actions**) добавьте секреты:
   * `SERVER_HOST` — IP-адрес сервера;
   * `SERVER_USER` — имя пользователя на сервере;
   * `SSH_PRIVATE_KEY` — приватный SSH-ключ для доступа к серверу.
5. Сделайте `git push origin main` — проект автоматически протестируется и развернется на сервере.
