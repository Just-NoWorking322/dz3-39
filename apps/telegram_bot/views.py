import json
import logging

from asgiref.sync import async_to_sync
from django.conf import settings
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from telegram import Update

logger = logging.getLogger(__name__)

_application = None


def get_bot_application():
    global _application
    if _application is None:
        from bot.bot import build_application
        _application = build_application()
        async_to_sync(_application.initialize)()
    return _application


@csrf_exempt
@require_POST
def telegram_webhook(request, secret: str):
    if secret != settings.TELEGRAM_WEBHOOK_SECRET:
        return HttpResponseForbidden('invalid secret')

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({'ok': False, 'error': 'bad json'}, status=400)

    app = get_bot_application()
    update = Update.de_json(payload, app.bot)
    if update is None:
        return JsonResponse({'ok': False, 'error': 'bad update'}, status=400)

    async_to_sync(app.process_update)(update)
    return JsonResponse({'ok': True})


def health(_request):
    return HttpResponse('ok')
