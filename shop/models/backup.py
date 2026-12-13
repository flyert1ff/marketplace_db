"""Содержит служебную модель журнала операций резервного копирования"""

from django.conf import settings
from django.db import models
from django.db.models import Q

from shop.constants.backup import BackupStatusChoices, BackupTriggerChoices
from shop.constants.domain import DefaultValues, DomainBounds, FieldLengths
from shop.constants.labels import DisplayTemplates, PluralNames, VerboseNames
from shop.constants.schema import ConstraintNames, RelatedNames, TableNames


class BackupLog(models.Model):
    """Представляет запись журнала создания и отправки резервной копии на SFTP

    Attributes:
        created_at:      дата и время выполнения операции
        filename:        имя сформированного файла архива резервной копии
        file_size_bytes: размер файла резервной копии в байтах
        trigger_type:    способ запуска (вручную или по расписанию)
        status:          итоговый статус операции
        initiated_by:    администратор, запустивший копирование вручную
        error_message:   подробное описание ошибки при сбое операции
    """

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=VerboseNames.CREATED_AT,
    )
    filename = models.CharField(
        max_length=FieldLengths.NAME_LONG,
        verbose_name=VerboseNames.FILENAME,
    )
    file_size_bytes = models.BigIntegerField(
        default=DefaultValues.ZERO_INT,
        verbose_name=VerboseNames.FILE_SIZE,
    )
    trigger_type = models.CharField(
        max_length=FieldLengths.BACKUP_ENUM,
        choices=BackupTriggerChoices.choices,
        verbose_name=VerboseNames.TRIGGER_TYPE,
    )
    status = models.CharField(
        max_length=FieldLengths.BACKUP_ENUM,
        choices=BackupStatusChoices.choices,
        verbose_name=VerboseNames.STATUS,
    )
    initiated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name=RelatedNames.BACKUP_LOGS,
        verbose_name=VerboseNames.INITIATED_BY,
    )
    error_message = models.TextField(
        blank=True,
        default=DefaultValues.EMPTY_STRING,
        verbose_name=VerboseNames.ERROR_MESSAGE,
    )

    class Meta:
        """Определяет параметры таблицы и ограничения журнала бэкапов"""

        db_table            = TableNames.BACKUP_LOG
        verbose_name        = VerboseNames.BACKUP_LOG
        verbose_name_plural = PluralNames.BACKUP_LOGS
        constraints         = [
            models.CheckConstraint(
                condition=Q(trigger_type__in=BackupTriggerChoices.values),
                name=ConstraintNames.CHK_BACKUP_TRIGGER,
            ),
            models.CheckConstraint(
                condition=Q(status__in=BackupStatusChoices.values),
                name=ConstraintNames.CHK_BACKUP_STATUS,
            ),
            models.CheckConstraint(
                condition=Q(file_size_bytes__gte=DomainBounds.FILE_SIZE_MIN),
                name=ConstraintNames.CHK_BACKUP_SIZE,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает строковое представление записи журнала бэкапов

        Returns:
            имя файла и статус выполнения операции
        """
        return DisplayTemplates.BACKUP_LOG.format(
            filename=self.filename,
            status=self.get_status_display(),
        )