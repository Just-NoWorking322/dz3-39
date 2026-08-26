from django.urls import path

from .views import health, telegram_webhook

urlpatterns = [
    path('health/', health, name='bot-health'),
    path('webhook/<str:secret>/', telegram_webhook, name='telegram-webhook'),
]
