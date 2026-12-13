"""Содержит константы резервного копирования, ротации и SFTP-подключения"""

from django.db import models


class BackupTriggerChoices(models.TextChoices):
    """Определяет способ запуска операции резервного копирования"""

    MANUAL    = 'MANUAL',    'Вручную (администратор)'
    SCHEDULED = 'SCHEDULED', 'По расписанию'


class BackupStatusChoices(models.TextChoices):
    """Определяет итоговый статус операции резервного копирования"""

    SUCCESS = 'SUCCESS', 'Успешно'
    FAILED  = 'FAILED',  'Ошибка'


class BackupEnvKeys:
    """Определяет имена переменных окружения для подключения к SFTP"""

    SFTP_HOST     = 'SFTP_HOST'
    SFTP_PORT     = 'SFTP_PORT'
    SFTP_USER     = 'SFTP_USER'
    SFTP_PASSWORD = 'SFTP_PASSWORD'


class BackupConfig:
    """Определяет технические параметры pg_dump, ротации и расписания"""

    FILENAME_TEMPLATE     = 'backup_{timestamp}.dump'
    TIMESTAMP_FORMAT      = '%Y-%m-%d_%H-%M-%S'
    FILENAME_PREFIX       = 'backup_'
    FILENAME_EXT          = '.dump'
    RETENTION_DAYS        = 7
    SECONDS_PER_DAY       = 86400
    PG_DUMP_BIN           = 'pg_dump'
    PG_DUMP_FORMAT        = '-Fc'
    PGPASSWORD_ENV        = 'PGPASSWORD'
    SFTP_REMOTE_DIR       = 'backups'
    SFTP_PORT_DEFAULT     = 2222
    LOGS_LIMIT            = 50
    SCHEDULER_CRON_HOUR   = 3
    SCHEDULER_CRON_MINUTE = 0


class BackupMessages:
    """Определяет сообщения сервиса, CLI-команд и интерфейса бэкапов"""

    HELP_BACKUP       = 'Создает резервную копию БД через pg_dump и отправляет на SFTP'
    HELP_SCHEDULER    = 'Запускает фоновый планировщик ежедневного резервного копирования'
    MISSING_ENV       = 'В файле .env не заданы параметры подключения к БД или SFTP'
    PG_DUMP_MISSING   = 'Утилита pg_dump не найдена в системе'
    BACKUP_SUCCESS    = 'Резервная копия {filename} успешно отправлена на SFTP ({size} байт)'
    BACKUP_FAILED     = 'Сбой резервного копирования: {error}'
    SCHEDULER_STARTED = 'Планировщик резервного копирования запущен (ежедневно в 03:00)'