"""Содержит management-команду инициализации ролей приложения и демо-учеток"""

from typing import Any

from django.core.management.base import BaseCommand, CommandError

from shop.constants.auth import AuthMessages
from shop.services.auth import AuthService


class Command(BaseCommand):
    """Создает три роли приложения и привязывает демонстрационные аккаунты"""

    help = AuthMessages.HELP_TEXT

    def handle(self, *args: Any, **options: Any) -> None:
        """Запускает инициализацию ролевой модели приложения

        Args:
            args:    позиционные аргументы команды
            options: именованные опции команды

        Raises:
            CommandError: если отсутствует переменная DEMO_USER_PASSWORD
        """
        try:
            AuthService.setup_roles_and_demo_users()
        except ValueError as err:
            raise CommandError(str(err)) from err

        self.stdout.write(self.style.SUCCESS(AuthMessages.ROLES_READY))