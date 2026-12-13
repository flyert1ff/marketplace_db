"""Содержит management-команду разового создания и отправки резервной копии"""

from typing import Any

from django.core.management.base import BaseCommand, CommandError

from shop.constants.backup import (
    BackupMessages,
    BackupStatusChoices,
    BackupTriggerChoices,
)
from shop.services.backup import BackupService


class Command(BaseCommand):
    """Запускает создание дампа БД, отправку по SFTP и ротацию старых копий"""

    help = BackupMessages.HELP_BACKUP

    def handle(self, *args: Any, **options: Any) -> None:
        """Выполняет операцию резервного копирования с логированием в БД

        Args:
            args:    позиционные аргументы команды
            options: именованные опции команды

        Raises:
            CommandError: если операция резервного копирования завершилась ошибкой
        """
        log = BackupService.create_and_upload_backup(BackupTriggerChoices.SCHEDULED)
        if log.status == BackupStatusChoices.FAILED:
            raise CommandError(BackupMessages.BACKUP_FAILED.format(error=log.error_message))

        self.stdout.write(
            self.style.SUCCESS(
                BackupMessages.BACKUP_SUCCESS.format(
                    filename=log.filename,
                    size=log.file_size_bytes,
                )
            )
        )