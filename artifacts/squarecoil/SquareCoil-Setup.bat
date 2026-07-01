@echo off
setlocal enabledelayedexpansion
title SquareCoil ERP  –  First-Time Setup

:: ============================================================
::  SquareCoil ERP  –  One-Click Setup & Launch  (Windows)
::
::  Just double-click this file.  It will:
::    1. Check Python 3.10+
::    2. Create a virtual environment  (.venv)
::    3. Install all Python packages
::    4. Create your local .env (database config, secret key)
::    5. Create the SQLite database & run all migrations
::    6. Create the default admin user  (admin / admin123)
::    7. Collect static files
::    8. Open  http://localhost:8000  in your browser
::    9. Start the server
::
::  Run it any time – it skips steps that are already done.
:: ============================================================

cd /d "%~dp0"

echo.
echo  =====================================================
echo    SquareCoil ERP  –  Setup ^& Launch
echo  =====================================================
echo.

:: ── STEP 1 : Check Python ───────────────────────────────────
echo  [1/8]  Checking Python...

set PYTHON_EXE=
for %%p in (python python3) do (
    if "!PYTHON_EXE!"=="" (
        where %%p >nul 2>&1
        if not errorlevel 1 set PYTHON_EXE=%%p
    )
)

if "!PYTHON_EXE!"=="" (
    echo.
    echo  ERROR: Python not found on your system.
    echo.
    echo  Please install Python 3.10 or newer from:
    echo    https://www.python.org/downloads/
    echo.
    echo  IMPORTANT: On the installer, tick the box that says
    echo             "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

:: Check version is at least 3.10
for /f "tokens=2" %%v in ('!PYTHON_EXE! --version 2^>^&1') do set PYVER=%%v
for /f "tokens=1,2 delims=." %%a in ("!PYVER!") do (
    set PY_MAJOR=%%a
    set PY_MINOR=%%b
)
if !PY_MAJOR! LSS 3 (
    echo  ERROR: Python 3.10+ required. Found !PYVER!
    echo  Download from https://www.python.org/downloads/
    pause & exit /b 1
)
if !PY_MAJOR! EQU 3 if !PY_MINOR! LSS 10 (
    echo  ERROR: Python 3.10+ required. Found !PYVER!
    echo  Download from https://www.python.org/downloads/
    pause & exit /b 1
)
echo         Python !PYVER! found  ^(OK^)

:: ── STEP 2 : Virtual environment ────────────────────────────
echo  [2/8]  Setting up virtual environment...

if not exist ".venv\" (
    echo         Creating .venv ...
    !PYTHON_EXE! -m venv .venv
    if errorlevel 1 (
        echo  ERROR: Could not create virtual environment.
        pause & exit /b 1
    )
    echo         Virtual environment created.
) else (
    echo         .venv already exists  ^(skipping^)
)

:: Activate
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo  ERROR: Could not activate virtual environment.
    pause & exit /b 1
)

:: ── STEP 3 : Install packages ────────────────────────────────
echo  [3/8]  Installing Python packages (first run may take a minute)...
pip install --quiet --upgrade pip >nul 2>&1
pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo.
    echo  ERROR: Package installation failed.
    echo  Check your internet connection and try again.
    pause & exit /b 1
)
echo         All packages installed  ^(OK^)

:: ── STEP 4 : Environment file ────────────────────────────────
echo  [4/8]  Configuring environment...

if not exist ".env" (
    if exist ".env.example" (
        copy .env.example .env >nul
        echo         Created .env from .env.example
    ) else (
        :: Write a minimal .env if no example exists
        (
            echo SESSION_SECRET=change-me-please-use-a-long-random-string
            echo DEBUG=True
        ) > .env
        echo         Created default .env
    )

    :: Generate a real random secret key using Python
    for /f "delims=" %%k in ('python -c "import secrets; print(secrets.token_urlsafe(50))"') do set RNDKEY=%%k
    :: Replace the placeholder secret key in .env
    powershell -Command "(Get-Content .env) -replace 'change-me.*', '!RNDKEY!' | Set-Content .env"
    echo         Generated random SECRET_KEY
) else (
    echo         .env already exists  ^(skipping^)
)

:: Load .env into environment
for /f "usebackq tokens=1,* delims==" %%a in (".env") do (
    set line=%%a
    if not "!line:~0,1!"=="#" (
        if not "%%a"=="" if not "%%b"=="" set %%a=%%b
    )
)

:: ── STEP 5 : Database – migrations ───────────────────────────
echo  [5/8]  Setting up database...
echo         Running makemigrations...
python manage.py makemigrations --noinput 2>&1 | findstr /v "^$"
echo         Applying migrations...
python manage.py migrate --noinput
if errorlevel 1 (
    echo  ERROR: Database migration failed.
    pause & exit /b 1
)
echo         Database ready  ^(OK^)

:: ── STEP 6 : Admin user ───────────────────────────────────────
echo  [6/8]  Creating admin user...
python manage.py shell -c ^
"from apps.accounts.models import User; ^
already = User.objects.filter(username='admin').exists(); ^
User.objects.create_superuser('admin','admin@squarecoil.com','admin123',role='BOSS',first_name='Admin',last_name='User') if not already else None; ^
print('  Already exists.' if already else '  Created  admin / admin123')"
echo         Admin ready  ^(OK^)

:: ── STEP 7 : Static files ────────────────────────────────────
echo  [7/8]  Collecting static files...
python manage.py collectstatic --noinput >nul 2>&1
echo         Static files ready  ^(OK^)

:: ── STEP 8 : Launch ──────────────────────────────────────────
echo  [8/8]  Starting server...

echo.
echo  =====================================================
echo    Setup complete!
echo.
echo    URL  :  http://localhost:8000
echo    User :  admin
echo    Pass :  admin123
echo.
echo    Press Ctrl+C  in this window to stop the server.
echo  =====================================================
echo.

:: Wait 2 seconds then open browser
ping 127.0.0.1 -n 3 >nul
start "" "http://localhost:8000"

python manage.py runserver 0.0.0.0:8000

:: If the server exits, pause so the user can read the output
echo.
echo  Server stopped.
pause
