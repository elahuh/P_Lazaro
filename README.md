# Research Center (Django)

This is a small Django app to collect and organize research items — papers, methods, datasets, and notes. Add metadata, upload supporting files, and browse your research library.

## Quick start (Windows)

1. Create and activate virtualenv (already present in this project as `.venv`):

```powershell
cd C:\Users\Ela\Desktop\final_projniela\clone
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

2. Run migrations and create a superuser:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

3. Start development server:

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## A friendlier intro

Welcome to Research Center — a collaborative hub for your research materials. Add papers, upload supplementary files, tag and annotate items, and keep your work organized. If you want features like tagging, import, or sharing, I can add them.

## Features

- Add research items with title, author, description, published date, identifiers (ISBN/DOI), cover image, and optional files (PDF, datasets).
- Browse items, view details, download uploaded files.
- Admin interface at `/admin/` to manage items.
- Client-side validation prevents uploads larger than 50 MB and enforces allowed extensions.

## File storage

- Uploaded images are saved under `media/book_images/`.
- Uploaded item files are saved under `media/books/`.

## Switching to a remote MySQL database

Set the environment variable `DB_ENGINE=mysql` and provide the usual `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`. The project includes a PyMySQL shim; if you prefer `mysqlclient`, install it into the virtualenv (Windows may require C++ build tools).

## Notes

- This project is configured for development. For production, use a secure configuration, proper static/media serving, and a production WSGI/ASGI server.
- If you want additional improvements (search, pagination controls, tags, bulk import), tell me what you'd like and I can implement them.

## Docker (optional)

A simple Docker setup is provided for containerized runs. By default this uses the project's SQLite DB and binds port 8000.

Build the image and start the service:

```bash
docker compose build
docker compose up --build
```

The app will be available at http://localhost:8000.

Notes:
- The `start.sh` entrypoint runs migrations and `collectstatic` on container start.
- For a production-ready setup you may want to use a managed database (MySQL/Postgres) and configure static/media hosting.
- If you want `docker-compose` to include a MySQL service, tell me and I will add it and update the environment variables accordingly.
