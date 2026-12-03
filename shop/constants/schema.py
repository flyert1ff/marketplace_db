"""Содержит константы схемы базы данных: таблицы, поля, связи, индексы"""


class TableNames:
    """Определяет физические имена таблиц в PostgreSQL

    Attributes:
        CATEGORY:          таблица категорий товаров
        PRODUCT:           таблица карточек товаров
        CUSTOMER:          таблица покупателей
        CUSTOMER_PROFILE:  таблица профилей покупателей
        SELLER:            таблица продавцов
        SELLER_REQUISITES: таблица реквизитов продавцов
        PRODUCT_OFFER:     таблица торговых предложений
    """

    CATEGORY          = 'category'
    PRODUCT           = 'product'
    CUSTOMER          = 'customer'
    CUSTOMER_PROFILE  = 'customer_profile'
    SELLER            = 'seller'
    SELLER_REQUISITES = 'seller_requisites'
    PRODUCT_OFFER     = 'product_offer'


class FieldNames:
    """Определяет имена полей моделей для построения индексов и ограничений

    Attributes:
        NAME:    поле наименования
        PRICE:   поле цены
        PRODUCT: внешний ключ на товар
        SELLER:  внешний ключ на продавца
    """

    NAME    = 'name'
    PRICE   = 'price'
    PRODUCT = 'product'
    SELLER  = 'seller'


class RelatedNames:
    """Определяет имена обратных связей (related_name) для ORM

    Attributes:
        SUBCATEGORIES: обратная связь для дочерних категорий
        PRODUCTS:      обратная связь для товаров
        PROFILE:       обратная связь для профиля покупателя
        REQUISITES:    обратная связь для реквизитов продавца
        OFFERS:        обратная связь для торговых предложений
    """

    SUBCATEGORIES = 'subcategories'
    PRODUCTS      = 'products'
    PROFILE       = 'profile'
    REQUISITES    = 'requisites'
    OFFERS        = 'offers'


class ModelRefs:
    """Определяет строковые ссылки на модели для отложенного связывания

    Attributes:
        SELF: ссылка модели на саму себя
    """

    SELF = 'self'


class ConstraintNames:
    """Определяет имена ограничений целостности на уровне СУБД

    Attributes:
        CHK_PROFILE_GENDER:      ограничение допустимых значений пола
        CHK_SELLER_RATING:       ограничение диапазона рейтинга продавца
        CHK_OFFER_PRICE:         ограничение положительной цены предложения
        CHK_OFFER_STOCK:         ограничение неотрицательного остатка
        UQ_OFFER_PRODUCT_SELLER: уникальность пары товар-продавец
    """

    CHK_PROFILE_GENDER      = 'chk_profile_valid_gender'
    CHK_SELLER_RATING       = 'chk_seller_rating_range'
    CHK_OFFER_PRICE         = 'chk_offer_price_positive'
    CHK_OFFER_STOCK         = 'chk_offer_stock_non_negative'
    UQ_OFFER_PRODUCT_SELLER = 'uq_offer_product_seller'


class IndexNames:
    """Определяет имена пользовательских индексов базы данных

    Attributes:
        PRODUCT_NAME: индекс для поиска товаров по названию
        OFFER_PRICE:  индекс для фильтрации предложений по цене
    """

    PRODUCT_NAME = 'idx_product_name'
    OFFER_PRICE  = 'idx_offer_price'
