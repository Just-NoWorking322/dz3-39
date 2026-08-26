#!/bin/sh
set -e

mkdir -p /app/data /app/staticfiles /app/media

# SQLite на томе в Docker
if [ -n "$SQLITE_PATH" ]; then
  export DJANGO_SQLITE_PATH="$SQLITE_PATH"
fi

python manage.py migrate --noinput
python manage.py collectstatic --noinput

if [ -n "$PUBLIC_BASE_URL" ] && [ -n "$TELEGRAM_BOT_TOKEN" ]; then
  python scripts/set_webhook.py || true
fi

exec "$@"
