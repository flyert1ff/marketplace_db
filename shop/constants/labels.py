"""Содержит текстовые подписи полей, заголовки моделей и шаблоны отображения"""


class VerboseNames:
    """Определяет человекочитаемые названия полей и сущностей"""

    PARENT_CATEGORY  = 'Родительская категория'
    CATEGORY         = 'Категория'
    NAME             = 'Название'
    PRODUCT_NAME     = 'Название товара'
    DESCRIPTION      = 'Описание'
    PRODUCT          = 'Товар'
    FIRST_NAME       = 'Имя'
    LAST_NAME        = 'Фамилия'
    EMAIL            = 'Email'
    CUSTOMER         = 'Покупатель'
    PHONE            = 'Телефон'
    BIRTH_DATE       = 'Дата рождения'
    GENDER           = 'Пол'
    CUSTOMER_PROFILE = 'Профиль покупателя'


class PluralNames:
    """Определяет человекочитаемые названия сущностей во множественном числе"""

    CATEGORIES        = 'Категории'
    PRODUCTS          = 'Товары'
    CUSTOMERS         = 'Покупатели'
    CUSTOMER_PROFILES = 'Профили покупателей'


class DisplayTemplates:
    """Определяет шаблоны форматирования для строкового представления моделей"""

    CUSTOMER_FULL_NAME = '{last_name} {first_name}'
    CUSTOMER_PROFILE   = 'Профиль: {customer}'
