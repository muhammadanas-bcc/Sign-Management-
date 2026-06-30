@echo off
:: ================================================================
:: SquareCoil ERP – One-command local dev launcher (Windows)
:: ================================================================
:: Usage:  Double-click run_local.bat  OR  run it from CMD/PowerShell
:: Requirements: Python 3.10 or newer (added to PATH)
:: ================================================================
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo =========================================
echo   SquareCoil ERP  –  Local Setup
echo =========================================
echo.

:: ── 1. Check Python ──────────────────────────────────────────────
where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Download from https://python.org
    echo        Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo [OK] Python %PYVER% found

:: ── 2. Create virtual environment if needed ──────────────────────
if not exist ".venv\" (
    echo -- Creating virtual environment...
    python -m venv .venv
)

:: ── 3. Activate venv ────────────────────────────────────────────
call .venv\Scripts\activate.bat

:: ── 4. Install requirements ──────────────────────────────────────
echo -- Installing requirements (only missing ones)...
pip install -q -r requirements.txt

:: ── 5. Copy .env if missing ─────────────────────────────────────
if not exist ".env" (
    copy .env.example .env >nul
    echo -- Created .env from .env.example (SQLite defaults)
)

:: ── 6. Load .env vars into environment ──────────────────────────
for /f "usebackq tokens=1,* delims==" %%a in (".env") do (
    set line=%%a
    if not "!line:~0,1!"=="#" (
        if not "%%a"=="" if not "%%b"=="" set %%a=%%b
    )
)

:: ── 7. Run migrations + server ──────────────────────────────────
echo.
echo -- Running makemigrations...
python manage.py makemigrations --noinput

echo -- Applying migrations...
python manage.py migrate --noinput

echo -- Collecting static files...
python manage.py collectstatic --noinput 2>nul

echo -- Creating default admin if needed...
python manage.py shell -c "from apps.accounts.models import User; User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin','admin@squarecoil.com','admin123',role='BOSS',first_name='Admin',last_name='User')"

echo.
echo =========================================
echo   Server starting at http://localhost:8000
echo   Login: admin / admin123
echo =========================================
echo.
python manage.py runserver 0.0.0.0:8000

pause
