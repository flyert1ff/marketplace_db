"""Содержит сервисный слой создания, SFTP-отправки и ротации резервных копий"""

import os
import subprocess
import tempfile
from pathlib import Path

import paramiko
from django.contrib.auth.models import AbstractBaseUser
from django.db.models import QuerySet
from django.utils import timezone

from config.constants import DbDefaults, EnvKeys
from shop.constants.backup import (
    BackupConfig,
    BackupEnvKeys,
    BackupMessages,
    BackupStatusChoices,
)
from shop.constants.domain import DefaultValues
from shop.models import BackupLog


class BackupService:
    """Инкапсулирует операции резервного копирования PostgreSQL и работы с журналом"""

    @staticmethod
    def get_recent_logs() -> QuerySet[BackupLog]:
        """Возвращает последние записи журнала операций резервного копирования

        Returns:
            набор объектов BackupLog, отсортированный по убыванию даты
        """
        return (
            BackupLog.objects
            .select_related('initiated_by')
            .order_by('-created_at')[:BackupConfig.LOGS_LIMIT]
        )

    @staticmethod
    def has_latest_failure() -> bool:
        """Проверяет, завершилась ли последняя операция резервного копирования ошибкой

        Returns:
            истина, если последняя запись в журнале имеет статус FAILED
        """
        latest = BackupLog.objects.order_by('-created_at').first()
        return latest is not None and latest.status == BackupStatusChoices.FAILED

    @staticmethod
    def create_and_upload_backup(
        trigger_type: str,
        user: AbstractBaseUser | None = None,
    ) -> BackupLog:
        """Создает дамп БД через pg_dump, отправляет по SFTP, чистит старые и пишет лог

        Args:
            trigger_type: способ запуска (ручной или по расписанию)
            user:         инициатор ручного запуска (или None для расписания)

        Returns:
            созданная запись BackupLog с результатом операции
        """
        timestamp = timezone.localtime().strftime(BackupConfig.TIMESTAMP_FORMAT)
        filename  = BackupConfig.FILENAME_TEMPLATE.format(timestamp=timestamp)

        try:
            db_cfg   = BackupService._load_db_env()
            sftp_cfg = BackupService._load_sftp_env()

            with tempfile.TemporaryDirectory() as tmp_dir:
                local_path = Path(tmp_dir) / filename
                BackupService._run_pg_dump(local_path, *db_cfg)
                file_size = local_path.stat().st_size
                BackupService._upload_and_rotate_sftp(local_path, filename, *sftp_cfg)

            return BackupLog.objects.create(
                filename=filename,
                file_size_bytes=file_size,
                trigger_type=trigger_type,
                status=BackupStatusChoices.SUCCESS,
                initiated_by=user,
            )
        except subprocess.CalledProcessError as err:
            err_text = (err.stderr or str(err)).strip()
        except FileNotFoundError:
            err_text = BackupMessages.PG_DUMP_MISSING
        except (paramiko.SSHException, OSError, ValueError) as err:
            err_text = str(err)

        return BackupLog.objects.create(
            filename=filename,
            file_size_bytes=DefaultValues.ZERO_INT,
            trigger_type=trigger_type,
            status=BackupStatusChoices.FAILED,
            initiated_by=user,
            error_message=err_text,
        )

    @staticmethod
    def _load_db_env() -> tuple[str, str, str, str, str]:
        """Считывает параметры подключения к БД для pg_dump из окружения

        Returns:
            кортеж (db_name, user, password, host, port)

        Raises:
            ValueError: если обязательные переменные БД отсутствуют
        """
        db_name  = os.environ.get(EnvKeys.DB_NAME)
        user     = os.environ.get(EnvKeys.ADMIN_USER)
        password = os.environ.get(EnvKeys.ADMIN_PASSWORD)
        if not all((db_name, user, password)):
            raise ValueError(BackupMessages.MISSING_ENV)


        host = os.environ.get(EnvKeys.DB_HOST, DbDefaults.HOST)
        port = os.environ.get(EnvKeys.DB_PORT, DbDefaults.PORT)
        return db_name, user, password, host, port

    @staticmethod
    def _load_sftp_env() -> tuple[str, int, str, str]:
        """Считывает параметры подключения к удаленному SFTP-узлу из окружения

        Returns:
            кортеж (host, port, username, password)

        Raises:
            ValueError: если учетные данные SFTP не заданы
        """
        host     = os.environ.get(BackupEnvKeys.SFTP_HOST)
        user     = os.environ.get(BackupEnvKeys.SFTP_USER)
        password = os.environ.get(BackupEnvKeys.SFTP_PASSWORD)
        raw_port = os.environ.get(BackupEnvKeys.SFTP_PORT, str(BackupConfig.SFTP_PORT_DEFAULT))
        if not all((host, user, password)):
            raise ValueError(BackupMessages.MISSING_ENV)

        return host, int(raw_port), user, password

    @staticmethod
    def _run_pg_dump(
        output_path: Path,
        db_name: str,
        user: str,
        password: str,
        host: str,
        port: str,
    ) -> None:
        """Запускает штатную утилиту pg_dump с передачей пароля через переменную среды

        Args:
            output_path: путь к временному файлу дампа
            db_name:     имя базы данных
            user:        имя пользователя БД
            password:    пароль пользователя БД
            host:        хост PostgreSQL
            port:        порт PostgreSQL
        """
        pg_env = os.environ.copy()
        pg_env[BackupConfig.PGPASSWORD_ENV] = password

        cmd = [
            BackupConfig.PG_DUMP_BIN,
            BackupConfig.PG_DUMP_FORMAT,
            '-h', host,
            '-p', port,
            '-U', user,
            '-f', str(output_path),
            db_name,
        ]
        subprocess.run(cmd, env=pg_env, capture_output=True, text=True, check=True)

    @staticmethod
    def _upload_and_rotate_sftp(
        local_path: Path,
        filename: str,
        host: str,
        port: int,
        user: str,
        password: str,
    ) -> None:
        """Передает архив на SFTP-сервер и удаляет устаревшие копии согласно политике ротации

        Args:
            local_path: путь к локальному временному файлу дампа
            filename:   имя целевого файла на удаленном сервере
            host:       адрес SFTP-сервера
            port:       порт SFTP-сервера
            user:       логин SFTP
            password:   пароль SFTP
        """
        transport = paramiko.Transport((host, port))
        sftp      = None
        try:
            transport.connect(username=user, password=password)
            sftp        = paramiko.SFTPClient.from_transport(transport)
            remote_path = f'{BackupConfig.SFTP_REMOTE_DIR}/{filename}'
            sftp.put(str(local_path), remote_path)

            cutoff_ts = timezone.now().timestamp() - (
                BackupConfig.RETENTION_DAYS * BackupConfig.SECONDS_PER_DAY
            )
            for entry in sftp.listdir_attr(BackupConfig.SFTP_REMOTE_DIR):
                is_backup = (
                    entry.filename.startswith(BackupConfig.FILENAME_PREFIX)
                    and entry.filename.endswith(BackupConfig.FILENAME_EXT)
                )
                if is_backup and entry.st_mtime is not None and entry.st_mtime < cutoff_ts:
                    sftp.remove(f'{BackupConfig.SFTP_REMOTE_DIR}/{entry.filename}')
        finally:
            if sftp is not None:
                sftp.close()
            transport.close()