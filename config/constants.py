"""Содержит константы конфигурации подключения к базе данных и ролей СУБД"""


class EnvKeys:
    """Определяет имена переменных окружения для параметров базы данных"""

    DB_NAME        = 'POSTGRES_DB'
    DB_HOST        = 'POSTGRES_HOST'
    DB_PORT        = 'POSTGRES_PORT'
    ADMIN_USER     = 'POSTGRES_USER'
    ADMIN_PASSWORD = 'POSTGRES_PASSWORD'
    APP_USER       = 'APP_DB_USER'
    APP_PASSWORD   = 'APP_DB_PASSWORD'


class DbDefaults:
    """Определяет значения по умолчанию для подключения к PostgreSQL"""

    ENGINE = 'django.db.backends.postgresql'
    HOST   = 'localhost'
    PORT   = '5432'

class SchemaCommands:
    """Определяет команды управления, требующие прав владельца схемы БД"""

    ADMIN_REQUIRED = (
        'migrate',
        'makemigrations',
        'sqlmigrate',
        'showmigrations',
        'flush',
    )


class RoleSqlTemplates:
    """Определяет SQL-шаблоны для настройки прав доступа на уровне СУБД"""

    CHECK_ROLE_EXISTS      = 'SELECT 1 FROM pg_roles WHERE rolname = %s'
    CREATE_ROLE            = 'CREATE ROLE {role} WITH LOGIN PASSWORD {password}'
    GRANT_CONNECT          = 'GRANT CONNECT ON DATABASE {db} TO {role}'
    GRANT_SCHEMA_USAGE     = 'GRANT USAGE ON SCHEMA public TO {role}'
    GRANT_TABLES           = 'GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO {role}'
    GRANT_SEQUENCES        = 'GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {role}'
    ALTER_DEFAULT_TABLES   = 'ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {role}'
    ALTER_DEFAULT_SEQ      = 'ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO {role}'
    CHECK_BACKUP_LOG_TABLE = "SELECT 1 FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'backup_log'"
    REVOKE_BACKUP_LOG      = 'REVOKE UPDATE, DELETE, TRUNCATE ON TABLE backup_log FROM {role}'


class RoleMessages:
    """Определяет информационные и ошибочные сообщения команды настройки ролей"""

    HELP_TEXT      = 'Создает непривилегированную роль приложения в PostgreSQL и выдает минимальные права'
    MISSING_ENV    = 'В файле .env не заданы обязательные переменные окружения'
    ROLE_CREATED   = 'Роль {role} успешно создана и получила права доступа'
    ROLE_EXISTS    = 'Роль {role} уже существует, права доступа обновлены'

class SessionConfig:
    """Определеяет параметры безопасности пользовательских сессий и cookies"""

    COOKIE_HTTPONLY = True
    CSRF_HTTPONLY   = True
    COOKIE_SAMESITE = 'Lax'
    SESSION_AGE_SEC = 28800

class AuthRedirectConfig:
    """Определяет имена маршрутов для перенаправления при входе и выходе"""

    LOGIN_URL           = 'login'
    LOGIN_REDIRECT_URL  = 'home'
    LOGOUT_REDIRECT_URL = 'login'

class MessageTagConfig:
    """Определяет соответствие уровней сообщений Django классам Bootstrap 5"""

    ERROR_CLASS = 'danger'

class StaticConfig:
    """Определяет имя каталога для сборки статических файлов"""

    STATIC_ROOT_DIR = 'staticfiles'