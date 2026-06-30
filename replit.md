# SquareCoil ERP

A complete ERP system for sign manufacturing companies — manages leads, customers, estimates, jobs, production, inventory, installation, finance, and reporting.

## Run & Operate

- Workflow: `artifacts/squarecoil: web` — starts the Django ERP on port 8000
- Default login: `admin` / `admin123`
- `bash artifacts/squarecoil/start.sh` — manual start (auto-runs migrations, collectstatic, creates admin)
- Required env: `SESSION_SECRET` — Django secret key (falls back to dev default if unset)
- Optional env: `DATABASE_URL` — PostgreSQL; SQLite used automatically when not set

## Stack

- Django 6.0 + SQLite (dev) / PostgreSQL (prod)
- Bootstrap 5 + custom CSS (dark navy `#0f172a`, amber `#f59e0b` accent)
- WhiteNoise for static files
- Custom User model with 7 roles: BOSS, PROJECT_MANAGER, SALES, PRODUCTION, INSTALLATION, FINANCE, ADMIN

## Where things live

- Django project: `artifacts/squarecoil/`
- Apps: `artifacts/squarecoil/apps/` (accounts, leads, customers, estimates, pricing, jobs, production, inventory, installation, finance, reports, notifications, dashboard, core)
- Templates: `artifacts/squarecoil/templates/`
- Static: `artifacts/squarecoil/static/` → collected to `staticfiles/`
- Settings: `artifacts/squarecoil/squarecoil/settings.py`
- Start script: `artifacts/squarecoil/start.sh`

## Architecture decisions

- `X_FRAME_OPTIONS = 'ALLOWALL'` — required for Replit preview pane (iframe) to load the app
- `CSRF_TRUSTED_ORIGINS` includes `*.replit.dev` and `*.replit.app` for form submissions through proxy
- `start.sh` always runs `makemigrations` + `migrate` on boot — zero-friction schema updates
- `SESSION_SECRET` env var → Django `SECRET_KEY`
- Migration files are committed, so `makemigrations` on boot is idempotent

## Gotchas

- If port 8000 is busy after a crash: `fuser -k 8000/tcp` then restart the workflow
- Artifact command uses absolute path: `PORT=8000 bash /home/runner/workspace/artifacts/squarecoil/start.sh`
- Never remove `XFrameOptionsMiddleware` from MIDDLEWARE — instead keep `X_FRAME_OPTIONS = 'ALLOWALL'` in settings

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Pointers

- See `.agents/memory/squarecoil-erp.md` for full app architecture and migration gotchas
