# EAIMS — Equipment & Asset Inventory Management System

A Django-based asset, inventory and request management system with a React frontend. This repository contains the backend Django project (`bhumi_eaims/`) and a separate frontend app (`frontend/`). The project uses SQLite for local development and includes typical Django apps such as `accounts`, `inventory`, `reports`, and `notifications`.

Key directories
- `bhumi_eaims/` — Django project and apps (primary backend code).
- `frontend/` — React frontend (CRA with CRACO configuration).
- `db.sqlite3` — development SQLite database (root-level copy).
- `tests/` — test helpers and test suites.
- `templates/`, `static/` — Django templates and static assets.

Tech stack
- Python 3.8+ and Django
- SQLite (development)
- React (frontend) with CRACO

Prerequisites
- Python 3.8 or newer
- Node.js 14+ and npm (or Yarn)
- Git

Backend (development) — quick start

1. Create and activate a virtual environment

Windows (PowerShell):

```powershell
cd bhumi_eaims
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
cd bhumi_eaims
python3 -m venv .venv
source .venv/bin/activate
```

2. Install Python dependencies

```bash
pip install -r requirements.txt
```

3. Run database migrations and create a superuser

```bash
python manage.py migrate
python manage.py createsuperuser
```

4. Start the Django development server

```bash
python manage.py runserver
# or for a production-like Windows server use the included run_waitress.py
python run_waitress.py
```

Frontend (development)

1. Install frontend dependencies

```bash
cd frontend
npm install
```

2. Start the development server

```bash
npm start
```

3. Build for production

```bash
npm run build
```

Configuration & environment
- The Django settings live in `bhumi_eaims/config/` — set required environment variables such as `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` when deploying. For local development the project ships with sensible defaults and uses the included SQLite database.

Running tests

```bash
cd bhumi_eaims
python manage.py test
# or from workspace root
pytest -q
```

Database
- Development uses SQLite (`db.sqlite3`). For production use a managed DB (Postgres/MySQL) and configure `DATABASES` accordingly in Django settings or via `DATABASE_URL`.

Deployment notes
- Set `DEBUG = False` and configure `ALLOWED_HOSTS`.
- Collect static files with `python manage.py collectstatic` and serve via CDN or web server.
- Use a WSGI/ASGI server (Gunicorn/Uvicorn) or `run_waitress.py` (Windows) for production.

Contributing
- Please open issues or pull requests. Follow existing code style and run tests before submitting PRs.

License
- Add your project license here (e.g., MIT, Apache-2.0) as appropriate.

Contact
- For questions or help, open an issue or contact the maintainers listed in the project.

