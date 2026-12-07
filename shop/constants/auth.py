"""Содержит константы ролевой модели доступа, сессий и демонстрационных аккаунтов"""


class RoleNames:
    """Определяет названия трех ролей системы согласно заданию 1

    Attributes:
        ADMIN:    роль администратора платформы
        SELLER:   роль продавца (сотрудника магазина)
        CUSTOMER: роль покупателя (клиента)
    """

    ADMIN    = 'Администратор'
    SELLER   = 'Продавец'
    CUSTOMER = 'Покупатель'

    ALL = (ADMIN, SELLER, CUSTOMER)


class DemoUserConfigs:
    """Определяет логины демонстрационных аккаунтов для проверки ролей

    Attributes:
        ENV_PASSWORD:      имя переменной окружения с паролем демо-учеток
        ADMIN_USERNAME:    логин демонстрационного администратора
        SELLER_USERNAME:   логин демонстрационного продавца
        CUSTOMER_USERNAME: логин демонстрационного покупателя
        ADMIN_EMAIL:       почта администратора
        SELLER_EMAIL:      почта продавца
        CUSTOMER_EMAIL:    почта покупателя
    """

    ENV_PASSWORD      = 'DEMO_USER_PASSWORD'
    ADMIN_USERNAME    = 'admin_demo'
    SELLER_USERNAME   = 'seller_demo'
    CUSTOMER_USERNAME = 'customer_demo'
    ADMIN_EMAIL       = 'admin_demo@example.com'
    SELLER_EMAIL      = 'seller_demo@example.com'
    CUSTOMER_EMAIL    = 'customer_demo@example.com'


class AuthFields:
    """Определяет имена обновляемых полей и аргументов фильтрации пользователей"""

    IS_ACTIVE = 'is_active'
    NAME      = 'name'


class AuthMessages:
    """Определяет служебные и ошибочные сообщения сервиса авторизации"""

    HELP_TEXT         = 'Создает 3 базовые роли доступа и демонстрационные учетные записи'
    MISSING_DEMO_PASS = 'В файле .env не задана переменная DEMO_USER_PASSWORD'
    ROLES_READY       = 'Роли и демонстрационные аккаунты готовы (админ, продавец, покупатель)'
    CANNOT_BLOCK_SELF = 'Администратор не может заблокировать собственную учетную запись'
    USER_NOT_FOUND    = 'Пользователь с указанным идентификатором не найден'