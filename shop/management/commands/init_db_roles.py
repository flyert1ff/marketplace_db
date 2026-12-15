"""Содержит management-команду для настройки ролевой модели доступа на уровне СУБД"""

import os
from typing import Any

import psycopg
from django.core.management.base import BaseCommand, CommandError
from psycopg import sql

from config.constants import DbDefaults, EnvKeys, RoleMessages, RoleSqlTemplates


class Command(BaseCommand):
    """Создает непривилегированного пользователя СУБД и настраивает привилегии"""

    help = RoleMessages.HELP_TEXT

    def handle(self, *args: Any, **options: Any) -> None:
        """Выполняет создание роли и назначение минимально необходимых прав

        Args:
            args:    позиционные аргументы команды
            options: именованные опции команды
        """
        db_name, admin_user, admin_pass, app_user, app_pass, host, port = self._load_env()

        with psycopg.connect(
            dbname=db_name,
            user=admin_user,
            password=admin_pass,
            host=host,
            port=port,
            autocommit=True,
        ) as conn:
            with conn.cursor() as cursor:
                created = self._ensure_role_exists(cursor, app_user, app_pass)
                self._grant_least_privileges(cursor, db_name, app_user)

        msg_template = RoleMessages.ROLE_CREATED if created else RoleMessages.ROLE_EXISTS
        self.stdout.write(self.style.SUCCESS(msg_template.format(role=app_user)))

    def _load_env(self) -> tuple[str, ...]:
        """Считывает и валидирует параметры подключения из переменных окружения

        Returns:
            кортеж параметров подключения и учетных данных

        Raises:
            CommandError: если обязательные переменные окружения не заполнены
        """
        required_keys = (
            EnvKeys.DB_NAME,
            EnvKeys.ADMIN_USER,
            EnvKeys.ADMIN_PASSWORD,
            EnvKeys.APP_USER,
            EnvKeys.APP_PASSWORD,
        )
        values = [os.environ.get(key) for key in required_keys]
        if not all(values):
            raise CommandError(RoleMessages.MISSING_ENV)

        host = os.environ.get(EnvKeys.DB_HOST, DbDefaults.HOST)
        port = os.environ.get(EnvKeys.DB_PORT, DbDefaults.PORT)
        return (*values, host, port)

    def _ensure_role_exists(self, cursor: psycopg.Cursor, app_user: str, app_pass: str) -> bool:
        """Создает роль в PostgreSQL, если она еще не существует

        Args:
            cursor:   активный курсор psycopg
            app_user: имя создаваемой роли приложения
            app_pass: пароль роли приложения

        Returns:
            истина, если роль была создана при текущем запуске
        """
        cursor.execute(RoleSqlTemplates.CHECK_ROLE_EXISTS, (app_user,))
        if cursor.fetchone():
            return False

        query = sql.SQL(RoleSqlTemplates.CREATE_ROLE).format(
            role=sql.Identifier(app_user),
            password=sql.Literal(app_pass),
        )
        cursor.execute(query)
        return True

    def _grant_least_privileges(self, cursor: psycopg.Cursor, db_name: str, app_user: str) -> None:
        """Выдает роли приложения минимальные права DML и чтения последовательностей

        Args:
            cursor:   активный курсор psycopg
            db_name:  имя целевой базы данных
            app_user: имя роли приложения
        """
        role_id = sql.Identifier(app_user)
        db_id   = sql.Identifier(db_name)

        cursor.execute(sql.SQL(RoleSqlTemplates.GRANT_CONNECT).format(db=db_id, role=role_id))
        cursor.execute(sql.SQL(RoleSqlTemplates.GRANT_SCHEMA_USAGE).format(role=role_id))
        cursor.execute(sql.SQL(RoleSqlTemplates.GRANT_TABLES).format(role=role_id))
        cursor.execute(sql.SQL(RoleSqlTemplates.GRANT_SEQUENCES).format(role=role_id))
        cursor.execute(sql.SQL(RoleSqlTemplates.ALTER_DEFAULT_TABLES).format(role=role_id))
        cursor.execute(sql.SQL(RoleSqlTemplates.ALTER_DEFAULT_SEQ).format(role=role_id))
        cursor.execute(RoleSqlTemplates.CHECK_BACKUP_LOG_TABLE)
        if cursor.fetchone():
            cursor.execute(sql.SQL(RoleSqlTemplates.REVOKE_BACKUP_LOG).format(role=role_id))
