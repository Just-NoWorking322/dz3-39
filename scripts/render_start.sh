#!/usr/bin/env bash
set -euo pipefail

python manage.py migrate --noinput
python manage.py collectstatic --noinput

export PUBLIC_BASE_URL="${PUBLIC_BASE_URL:-https://${RENDER_EXTERNAL_HOSTNAME}}"
export ALLOWED_HOSTS="${ALLOWED_HOSTS:-${RENDER_EXTERNAL_HOSTNAME},.onrender.com}"
export CSRF_TRUSTED_ORIGINS="${CSRF_TRUSTED_ORIGINS:-https://${RENDER_EXTERNAL_HOSTNAME}}"

python scripts/set_webhook.py || true

exec gunicorn main.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2
