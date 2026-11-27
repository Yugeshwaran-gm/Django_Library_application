# Quietleaf Library Catalogue

A server-rendered Django 5.2 library catalogue web application built with a calm, minimalistic, multi-tone editorial interface. Visitors can browse, search, filter by subject tag, inspect book and author pages, and view annotated catalogue statistics; librarians manage books, authors, and tags through Django Admin and staff-only forms.

## Features

- **Public Catalogue**: Paginated list of published books (`6` per page) with combined title/author search and subject tag filtering that persist across pagination.
- **Book & Author Pages**: Detailed book view (returning `404` for drafts) and author profile pages listing only published works.
- **Catalogue Statistics**: Annotated counts of published books per tag and average book price per author using Django ORM `annotate` and `aggregate`.
- **Staff Management**: Login- and staff-protected create/edit views using `BookForm`, enforcing that published books have a price greater than zero while preserving user input on validation errors.
- **Database Constraints & Seeding**: `CheckConstraint` guards for non-negative `price` and `stock`, plus a data migration seeding 12 published books and 1 draft book.
- **Health Check**: Lightweight `GET /health/` JSON endpoint in `core`.

## Project Structure

```text
config/     # Project settings (env-driven) and root URL routing
core/       # Base template, static CSS, login view, and /health/ endpoint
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

3. **Configure environment variables**

   Copy `.env.example` to `.env` (or export variables directly):

   ```bash
   cp .env.example .env
   ```

   For local development, ensure `DJANGO_DEBUG=True` is set in `.env`.

4. **Apply migrations (includes sample book seed data)**

   ```bash
   python manage.py migrate
   ```

5. **Create a staff superuser (optional, for admin and staff views)**

   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**

   ```bash
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/` in your browser.

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Dev fallback only when `DJANGO_DEBUG=True` | Required cryptographic secret key in production |
| `DJANGO_DEBUG` | `False` | Enable debug mode (`True` / `False`) |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` in debug | Comma-separated allowed hostnames |
| `DB_ENGINE` | `sqlite` | Set to `postgresql` to use PostgreSQL |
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

