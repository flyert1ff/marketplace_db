"""Содержит текстовые подписи полей, заголовки моделей и шаблоны отображения"""


class VerboseNames:
    """Определяет человекочитаемые названия полей и сущностей"""

    PARENT_CATEGORY   = 'Родительская категория'
    CATEGORY          = 'Категория'
    NAME              = 'Название'
    PRODUCT_NAME      = 'Название товара'
    DESCRIPTION       = 'Описание'
    PRODUCT           = 'Товар'
    FIRST_NAME        = 'Имя'
    LAST_NAME         = 'Фамилия'
    EMAIL             = 'Email'
    CUSTOMER          = 'Покупатель'
    PHONE             = 'Телефон'
    BIRTH_DATE        = 'Дата рождения'
    GENDER            = 'Пол'
    CUSTOMER_PROFILE  = 'Профиль покупателя'
    SHOP_NAME         = 'Название магазина'
    CONTACT_EMAIL     = 'Контактный email'
    RATING            = 'Рейтинг'
    SELLER            = 'Продавец'
    INN               = 'ИНН'
    BANK_ACCOUNT      = 'Расчетный счет'
    SELLER_REQUISITES = 'Реквизиты продавца'
    PRICE             = 'Цена'
    STOCK_QUANTITY    = 'Остаток на складе'
    PRODUCT_OFFER     = 'Торговое предложение'


class PluralNames:
    """Определяет человекочитаемые названия сущностей во множественном числе"""

    CATEGORIES        = 'Категории'
    PRODUCTS          = 'Товары'
    CUSTOMERS         = 'Покупатели'
    CUSTOMER_PROFILES = 'Профили покупателей'
    SELLERS           = 'Продавцы'
    SELLER_REQUISITES = 'Реквизиты продавцов'
    PRODUCT_OFFERS    = 'Торговые предложения'


class DisplayTemplates:
    """Определяет шаблоны форматирования для строкового представления моделей"""

    CUSTOMER_FULL_NAME = '{last_name} {first_name}'
    CUSTOMER_PROFILE   = 'Профиль: {customer}'
    SELLER_REQUISITES  = '{seller_name} (ИНН {inn})'
    PRODUCT_OFFER      = '{product_name} — {seller_name} ({price})'
