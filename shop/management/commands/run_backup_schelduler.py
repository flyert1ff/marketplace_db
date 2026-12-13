"""Содержит management-команду фонового планировщика резервного копирования"""

from typing import Any

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management.base import BaseCommand

from shop.constants.backup import (
    BackupConfig,
    BackupMessages,
    BackupTriggerChoices,
)
from shop.services.backup import BackupService


class Command(BaseCommand):
    """Запускает периодическое выполнение резервного копирования по расписанию"""

    help = BackupMessages.HELP_SCHEDULER

    def handle(self, *args: Any, **options: Any) -> None:
        """Инициализирует и запускает блокирующий планировщик APScheduler

        Args:
            args:    позиционные аргументы команды
            options: именованные опции команды
        """
        scheduler = BlockingScheduler()
        scheduler.add_job(
            BackupService.create_and_upload_backup,
            trigger=CronTrigger(
                hour=BackupConfig.SCHEDULER_CRON_HOUR,
                minute=BackupConfig.SCHEDULER_CRON_MINUTE,
            ),
            args=[BackupTriggerChoices.SCHEDULED],
        )
        self.stdout.write(self.style.SUCCESS(BackupMessages.SCHEDULER_STARTED))
        scheduler.start()