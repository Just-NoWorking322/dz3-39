"""Устанавливает Telegram webhook на PUBLIC_BASE_URL."""
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()

token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
base = os.environ.get('PUBLIC_BASE_URL', '').rstrip('/')
secret = os.environ.get('TELEGRAM_WEBHOOK_SECRET', '').strip()

if not token or not base or not secret:
    print('skip webhook: TELEGRAM_BOT_TOKEN / PUBLIC_BASE_URL / TELEGRAM_WEBHOOK_SECRET')
    sys.exit(0)

url = f'{base}/bot/webhook/{secret}/'
api = f'https://api.telegram.org/bot{token}/setWebhook'
resp = httpx.post(api, json={'url': url, 'drop_pending_updates': True}, timeout=30)
print('setWebhook', resp.status_code, resp.text)
resp.raise_for_status()
