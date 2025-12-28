# Restaurant Management System

A lightweight Django-based restaurant management system with real-time dashboards (Django Channels), background tasks (Celery), and role-based access control.

---

## 🚀 Quick start

### Requirements

- Python 3.13+
- Redis (for channels)
- PostgreSQL (recommended for production)
- uv for package management
- Docker & Docker Compose (optional, recommended for local full stack)

### Using Docker (recommended)

1. Copy or review environment variables in `src/.env` and set any production secrets.
2. Build and start services:

```bash
docker-compose up --build
```
3. Access the app at `http://localhost:1374` and Redis at `localhost:6379`.

### Local development without Docker

1. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

2. Install dependencies using uv (project uses `pyproject.toml`):

```bash
pip install uv
uv sync
```

3. Set up environment variables in `src/.env` (copy the .env.example and adjust). For local development you can keep `ENVIRONMENT=DEV` to use the bundled SQLite DB.

4. Run migrations, seed data, and start dev server (ASGI recommended):

```bash
cd src
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser_if_not_exists
python manage.py seed_restaurant_data
daphne config.asgi:application
```

> ⚠️ **Do not commit secrets** (like `SECRET_KEY`, DB passwords, or API keys) to version control.

---

## ✅ Demo credentials (created by `seed_restaurant_data`)

- **Manager**
  - username: `manager`
  - password: `manager123`
  - role: **manager** (full admin-ish permissions for tables, menu, and reports)

- **Cashier**
  - username: `cashier`
  - password: `cashier123`
  - role: **cashier** (can manage bills and view orders)

- **Waiter**
  - username: `waiter`
  - password: `waiter123`
  - role: **waiter** (can create orders and view kitchen dashboard)

> Tip: Run `python manage.py seed_restaurant_data` to recreate demo users, tables, menu items, orders, and bills.

---

## 🏗 Architecture overview

- **Django (apps/core)**: Main app that contains models, views, templates, and management commands.
  - Models: `Table`, `MenuItem`, `Order`, `OrderItem`, `Bill` (see `apps/core/models.py`).
  - Roles & permissions are defined with `django-role-permissions` in `apps/core/roles.py`.

- **Real-time features**: Implemented with **Django Channels** and **Redis** channel layer. WebSocket routing is in `apps/core/routing.py` and the consumer `DashboardConsumer` handles live dashboard updates.

- **ASGI Server**: `daphne` is used to run the ASGI application (`ASGI_APPLICATION = "config.asgi.application"`).

- **Background tasks**: Django signals are used to send email notifications.

- **Database**: Uses SQLite for local development by default, PostgreSQL in production (`ENVIRONMENT=PRD` uses `DATABASE_URL`).

- **Static & Media**: Static files are in `static/` and `STATIC_ROOT` is configured for collection.

---

## 🔧 Management & utilities

- Seed data: `python manage.py seed_restaurant_data`
- Create superuser: `python manage.py createsuperuser_if_not_exists`

---

## Deployment notes

- For production: run `daphne` behind a reverse proxy (Nginx), use Redis and PostgreSQL, and set `DEBUG=False`.
- Use environment variables (e.g., `DATABASE_URL`, `SECRET_KEY`, `REDIS_URL`) and a secrets manager for production secrets.

---

## 📚 Useful files

- `src/config/settings.py` — main Django settings
- `src/config/asgi.py` — ASGI application & Channels setup
- `src/apps/core/models.py` — domain models
- `src/apps/core/management/commands/seed_restaurant_data.py` — seeds demo data and users
- `docker-compose.yml` — docker setup for `web`, `db`, `redis`, and `celery`

---
