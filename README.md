# Quietleaf Library Catalogue

A server-rendered Django 5.2 library catalogue web application built with a calm, minimalistic, multi-tone editorial interface. Visitors can browse, search, filter by subject tag, inspect book and author pages, and view annotated catalogue statistics; librarians and the superadmin manage the catalogue with role-based access control (RBAC).

## Database

This project is configured to use **PostgreSQL** (`psycopg2-binary`) via `DB_ENGINE=postgresql` (with SQLite supported as a fallback when `DB_ENGINE=sqlite`).

## Role-Based Access Control (RBAC)

- **Super Admin (`is_superuser=True`)**:
  - Full CRUD access to Books, Authors, Tags, Staff accounts, and Deletion Approvals (both in the custom UI and Django Admin).
  - **Only the Super Admin** can create staff accounts and issue login credentials at `/staff/` (or `/admin/auth/user/`).
  - Can delete books directly or **Approve / Reject** staff book deletion requests at `/staff/deletions/`.
- **Staff (`is_staff=True, is_superuser=False`)**:
  - Can **only manage books** (create and edit books via `/books/new/`, `/books/<slug>/edit/`, and `/admin/catalog/book/`).
  - Cannot create, edit, or delete Authors, Tags, or User/Staff accounts.
  - Cannot delete books directly — must submit a deletion request (`/books/<slug>/request-delete/`) for Super Admin approval.

## Features

- **Public Catalogue**: Paginated list of published books (`6` per page) with combined title/author search and subject tag filtering that persist across pagination.
- **Book & Author Pages**: Detailed book view (returning `404` for drafts) and author profile pages listing only published works.
- **Catalogue Statistics**: Annotated counts of published books per tag and average book price per author (`₹` INR) using Django ORM `annotate` and `aggregate`.
- **Book Deletion Approval Workflow**: Staff submit removal requests with a reason; the Super Admin reviews and approves or rejects them in `/staff/deletions/`.
- **Database Constraints & Seeding**: `CheckConstraint` guards for non-negative `price` and `stock`, plus data migrations seeding 12 published books (with INR prices) and 1 draft book.
- **Health Check & Port Fallback**: Lightweight `GET /health/` JSON endpoint and automatic `runserver` port fallback (`8001`–`8099`) when port `8000` is occupied.

## Project Structure

```text
config/     # Project settings (env-driven) and root URL routing
core/       # Base template, static CSS, login view, admin restrictions, runserver command, /health/
catalog/    # Models, BookQuerySet, migrations, forms, views, admin, templates, tests
docs/       # Project screenshots
```

## Setup & Local Development

1. **Create and activate a virtual environment**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Create the PostgreSQL database**

   ```bash
   sudo -u postgres psql -c "CREATE DATABASE library_catalogue;"
   sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'postgres';"
   ```

4. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Update `POSTGRES_*` values in `.env` if your PostgreSQL username/password differs, and ensure `DJANGO_DEBUG=True` is set for local development.

5. **Apply migrations (includes sample book seed data)**

   ```bash
   python manage.py migrate
   ```

6. **Create the Super Admin account**

   ```bash
   python manage.py createsuperuser
   ```

   Or create `superadmin@gmail.com` non-interactively:

   ```bash
   DJANGO_SUPERUSER_PASSWORD="Admin@123" python manage.py createsuperuser --noinput \
     --username superadmin@gmail.com --email superadmin@gmail.com
   ```

7. **Run the development server**

   ```bash
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/` (or the fallback port printed if `8000` is in use).

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Dev fallback only when `DJANGO_DEBUG=True` | Required cryptographic secret key in production |
| `DJANGO_DEBUG` | `False` | Enable debug mode (`True` / `False`) |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` in debug | Comma-separated allowed hostnames |
| `DB_ENGINE` | `sqlite` (set `postgresql` in `.env`) | Database backend (`postgresql` or `sqlite`) |
| `SQLITE_PATH` | `db.sqlite3` | Custom SQLite database file path |
| `POSTGRES_DB` | `library_catalogue` | PostgreSQL database name |
| `POSTGRES_USER` | `postgres` | PostgreSQL user |
| `POSTGRES_PASSWORD` | `""` | PostgreSQL password |
| `POSTGRES_HOST` | `localhost` | PostgreSQL host |
| `POSTGRES_PORT` | `5432` | PostgreSQL port |
| `DJANGO_SECURE_SSL_REDIRECT` | `True` (when `DJANGO_DEBUG=False`) | Redirect HTTP to HTTPS in production |
| `DJANGO_SECURE_HSTS_SECONDS` | `31536000` (when `DJANGO_DEBUG=False`) | HSTS header duration in seconds |

## Running Tests & Deployment Checks

Run the test suite:

```bash
DJANGO_DEBUG=True python manage.py test
```

Run Django's production deployment check:

```bash
DJANGO_DEBUG=False \
DJANGO_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')" \
DJANGO_ALLOWED_HOSTS="example.com" \
python manage.py check --deploy
```

## Screenshots

- [Catalogue List with Search](docs/screenshots/01-list-search.png)
- [Book Detail Page](docs/screenshots/02-book-detail.png)
- [Catalogue Statistics Page](docs/screenshots/03-statistics.png)
