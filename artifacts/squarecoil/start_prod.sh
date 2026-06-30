#!/bin/bash
# SquareCoil ERP – production startup (gunicorn)
# NOTE: pip install runs in the BUILD step, not here.
set -e
cd "$(dirname "$0")"

echo ""
echo "==========================================="
echo "  SquareCoil ERP  –  Production startup..."
echo "==========================================="

echo "[1/3] Applying migrations..."
python manage.py migrate --noinput

echo "[2/3] Collecting static files..."
python manage.py collectstatic --noinput 2>/dev/null || true

echo "[3/3] Creating default admin user if needed..."
python manage.py shell -c "
from apps.accounts.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        'admin', 'admin@squarecoil.com', 'admin123',
        role='BOSS', first_name='Admin', last_name='User'
    )
    print('Admin user created.')
else:
    print('Admin user already exists.')
"

PORT=${PORT:-8080}
echo ""
echo "  Starting gunicorn on port $PORT"
echo ""

exec gunicorn squarecoil.wsgi:application \
  --bind "0.0.0.0:$PORT" \
  --workers 2 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
