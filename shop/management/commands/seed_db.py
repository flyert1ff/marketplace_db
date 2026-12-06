"""Содержит management-команду для наполнения базы данных тестовыми записями"""

from typing import Any

from django.core.management.base import BaseCommand

from shop.constants.seeding import SeedMessages
from shop.services.seeding import DatabaseSeeder


class Command(BaseCommand):
    """Запускает генератор тестовых данных для всех сущностей маркетплейса"""

    help = SeedMessages.HELP_TEXT

    def handle(self, *args: Any, **options: Any) -> None:
        """Выполняет наполнение базы данных и выводит статистику

        Args:
            args:    позиционные аргументы команды
            options: именованные опции команды
        """
        result = DatabaseSeeder().run()
        if result is None:
            self.stdout.write(self.style.WARNING(SeedMessages.ALREADY_SEEDED))
            return

        orders_cnt, items_cnt, reviews_cnt = result
        message = SeedMessages.SUCCESS.format(
            orders=orders_cnt,
            items=items_cnt,
            reviews=reviews_cnt,
        )
        self.stdout.write(self.style.SUCCESS(message))
