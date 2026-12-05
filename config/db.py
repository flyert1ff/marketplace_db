"""Содержит изолированную логику выбора учетной записи для подключения к СУБД"""

import os
from typing import Any

from config.constants import DbDefaults, EnvKeys, SchemaCommands


def is_schema_command(argv: list[str]) -> bool:
    """Проверяет, требует ли текущая CLI-команда прав администратора схемы

    Args:
        argv: список аргументов командной строки

    Returns:
        истина, если команда изменяет структуру схемы базы данных
    """
    return any(cmd in argv for cmd in SchemaCommands.ADMIN_REQUIRED)


def build_database_config(argv: list[str]) -> dict[str, Any]:
    """Формирует конфигурацию подключения к PostgreSQL с принципом наименьших привилегий

    Args:
        argv: список аргументов командной строки для выбора уровня прав

    Returns:
        словарь настроек базы данных в формате Django DATABASES
    """
    use_admin = is_schema_command(argv)
    user_key  = EnvKeys.ADMIN_USER if use_admin else EnvKeys.APP_USER
    pass_key  = EnvKeys.ADMIN_PASSWORD if use_admin else EnvKeys.APP_PASSWORD

    return {
        'ENGINE':   DbDefaults.ENGINE,
        'NAME':     os.environ.get(EnvKeys.DB_NAME),
        'USER':     os.environ.get(user_key) or os.environ.get(EnvKeys.ADMIN_USER),
        'PASSWORD': os.environ.get(pass_key) or os.environ.get(EnvKeys.ADMIN_PASSWORD),
        'HOST':     os.environ.get(EnvKeys.DB_HOST, DbDefaults.HOST),
        'PORT':     os.environ.get(EnvKeys.DB_PORT, DbDefaults.PORT),
    }