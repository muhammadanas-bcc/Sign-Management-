#!/bin/bash
# SquareCoil ERP – production startup (gunicorn)
set -e
cd "$(dirname "$0")"

echo ""
echo "==========================================="
echo "  SquareCoil ERP  –  Production startup..."
echo "==========================================="

# Install / ensure dependencies are current
echo "[1/5] Installing Python dependencies..."
pip install -q -r requirements.txt

echo "[2/5] Making migrations..."
python manage.py makemigrations --noinput 2>&1 | grep -v "^$" || true

echo "[3/5] Applying migrations..."
python manage.py migrate --noinput

echo "[4/5] Collecting static files..."
python manage.py collectstatic --noinput --clear 2>/dev/null || true

echo "[5/5] Creating default admin user if needed..."
python manage.py shell -c "
from apps.accounts.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        'admin', 'admin@squarecoil.com', 'admin123',
        role='BOSS', first_name='Admin', last_name='User'
    )
    print('  Admin user created.')
else:
    print('  Admin user already exists.')
"

PORT=${PORT:-8080}
echo ""
echo "==========================================="
echo "  Starting gunicorn on port $PORT"
echo "==========================================="
echo ""

exec gunicorn squarecoil.wsgi:application \
  --bind "0.0.0.0:$PORT" \
  --workers 2 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
