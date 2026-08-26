from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Запуск Telegram-бота в режиме polling (локально / Docker)'

    def handle(self, *args, **options):
        from bot.bot import main
        main()
