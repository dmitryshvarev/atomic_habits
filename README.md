# Atomic Habits Tracker (Бэкенд-часть SPA)

Бэкенд-сервис для трекера полезных привычек, разработанный по мотивам книги Джеймса Клира **«Атомные привычки»**. Проект реализован на стеке **Django + Django REST Framework + PostgreSQL** с управлением зависимостями через **Poetry**, асинхронной рассылкой напоминаний через **Telegram Bot API**, **Celery** и **Redis**.

---

## Основной функционал
* **Регистрация и JWT-авторизация** (`djangorestframework-simplejwt`).
* **CRUD для привычек** с разделением на полезные и приятные привычки.
* **Бизнес-валидация**:
  * Нельзя одновременно указывать вознаграждение и связанную привычку.
  * Время выполнения привычки — не более 120 секунд.
  * В связанные привычки можно добавлять только привычки с признаком приятной (`is_pleasant=True`).
  * У приятной привычки не может быть вознаграждения или связанной привычки.
  * Периодичность выполнения — не реже 1 раза в 7 дней (от 1 до 7).
* **Права доступа и пагинация**: доступ на изменение/удаление только у владельца; просмотр публичных привычек (`is_public=True`); вывод по 5 привычек на страницу.
* **Отложенные задачи и Telegram-уведомления**: ежеминутная проверка расписания через `Celery Beat` (`django-celery-beat`) и отправка напоминаний в Telegram.
* **Безопасность и документация**: настроен `CORS` (`django-cors-headers`) и интерактивная документация `Swagger / Redoc` (`drf-yasg`).

---

## Требования для запуска на Windows
1. **Python 3.11+**
2. **Poetry** (`pip install poetry` или официальный установщик)
3. **PostgreSQL 14+**
4. **Redis для Windows** (например, Memurai, Redis-x64 или через WSL / Docker)

---

## Установка и запуск (Windows + Poetry + PostgreSQL)

### 1. Клонирование и установка зависимостей
```powershell
git clone https://github.com/dmitryshvarev/atomic_habits.git
cd atomic_habits
poetry install
```

### 2. Создание базы данных в PostgreSQL
Откройте `psql` или `pgAdmin` и создайте пустую базу данных `atomic_habits`:
```sql
CREATE DATABASE atomic_habits;
```

### 3. Настройка переменных окружения
Скопируйте `.env.example` в `.env` и заполните данные подключения к PostgreSQL, `SECRET_KEY` и `TELEGRAM_BOT_TOKEN`:
```powershell
copy .env.example .env
```

### 4. Создание и применение миграций, запуск сервера
```powershell
poetry run python manage.py makemigrations
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

### 5. Запуск Redis и Celery на Windows
Убедитесь, что служба **Redis** запущена на порту `6379`. Откройте **два дополнительных окна терминала** в папке проекта:

**Терминал 1 — запуск Celery Worker** (на Windows обязательно указывать `--pool=solo`):
```powershell
poetry run celery -A config worker --loglevel=info --pool=solo
```

**Терминал 2 — запуск планировщика Celery Beat:**
```powershell
poetry run celery -A config beat --loglevel=info
```

---

## Документация API и основные эндпоинты

После запуска сервера интерактивная документация доступна по адресам:
* **Swagger UI:** `http://127.0.0`
* **Redoc:** `http://127.0.0`

### Основные маршруты:

| Метод | Эндпоинт | Описание |
| :--- | :--- | :--- |
| `POST` | `/api/users/register/` | Регистрация нового пользователя |
| `POST` | `/api/users/login/` | Получение JWT-токенов (`access` и `refresh`) |
| `POST` | `/api/users/token/refresh/` | Обновление `access`-токена |
| `POST` | `/api/users/telegram/bind/` | Привязка `tg_chat_id` для получения напоминаний |
| `GET` | `/api/habits/` | Список привычек текущего пользователя (пагинация по 5) |
| `POST` | `/api/habits/` | Создание новой привычки |
| `GET` | `/api/habits/public/` | Список публичных привычек (только чтение) |
| `PATCH` / `PUT` | `/api/habits/<id>/` | Редактирование своей привычки |
| `DELETE` | `/api/habits/<id>/` | Удаление своей привычки |

---

## Запуск тестов, проверка покрытия и линтер
*Примечание: для запуска тестов пользователь БД (`DB_USER`) в PostgreSQL должен иметь право на создание тестовой базы данных (`ALTER USER postgres CREATEDB;`).*

```powershell
poetry run coverage run --source='.' manage.py test
poetry run coverage report
poetry run ruff check --fix .
poetry run ruff format .
```
