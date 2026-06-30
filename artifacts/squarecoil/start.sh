#!/bin/bash
# SquareCoil ERP – server startup script (Replit + local)
set -e
cd "$(dirname "$0")"

echo ""
echo "==========================================="
echo "  SquareCoil ERP  –  Starting up..."
echo "==========================================="
echo ""

# If running locally (no DATABASE_URL), SQLite is used automatically.
# If DATABASE_URL is set (Replit Postgres), psycopg2 is used.

echo "[1/4] Making migrations..."
python manage.py makemigrations --noinput 2>&1 | grep -v "^$" || true

echo "[2/4] Applying migrations..."
python manage.py migrate --noinput

echo "[3/4] Collecting static files..."
python manage.py collectstatic --noinput 2>/dev/null || true

echo "[4/4] Creating default admin user..."
python manage.py shell -c "
from apps.accounts.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        'admin', 'admin@squarecoil.com', 'admin123',
        role='BOSS', first_name='Admin', last_name='User'
    )
    print('  ✓ Default admin created  →  username: admin  /  password: admin123')
else:
    print('  ✓ Admin user already exists')
"

echo ""
echo "==========================================="
echo "  Server starting on port ${PORT:-8000}"
echo "  Open  http://localhost:${PORT:-8000}"
echo "  Login: admin / admin123"
echo "==========================================="
echo ""

exec python manage.py runserver 0.0.0.0:${PORT:-8000}
