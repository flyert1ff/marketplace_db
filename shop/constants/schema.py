"""Содержит константы схемы базы данных: таблицы, поля, связи, индексы"""


class TableNames:
    """Определяет физические имена таблиц в PostgreSQL

    Attributes:
        CATEGORY: таблица категорий товаров
        PRODUCT: таблица карточек товаров
        CUSTOMER: таблица покупателей
        CUSTOMER_PROFILE: таблица профилей покупателей
    """

    CATEGORY         = 'category'
    PRODUCT          = 'product'
    CUSTOMER         = 'customer'
    CUSTOMER_PROFILE = 'customer_profile'


class FieldNames:
    """Определяет имена полей моделей для построения индексов

    Attributes:
        NAME: поле наименования
    """

    NAME = 'name'


class RelatedNames:
    """Определяет имена обратных связей для ORM

    Attributes:
        SUBCATEGORIES: обратная связь для дочерних категорий
        PRODUCTS: обратная связь для товаров
        PROFILE: обратная связь для профиля покупателя
    """

    SUBCATEGORIES = 'subcategories'
    PRODUCTS      = 'products'
    PROFILE       = 'profile'


class ModelRefs:
    """Определяет строковые ссылки на модели для отложенного связывания

    Attributes:
        SELF: ссылка модели на саму себя
    """

    SELF = 'self'


class ConstraintNames:
    """Определяет имена ограничений целостности на уровне СУБД

    Attributes:
        CHK_PROFILE_GENDER: ограничение допустимых значений пола
    """

    CHK_PROFILE_GENDER = 'chk_profile_valid_gender'


class IndexNames:
    """Определяет имена пользовательских индексов базы данных

    Attributes:
        PRODUCT_NAME: индекс для поиска товаров по названию
    """

    PRODUCT_NAME = 'idx_product_name'
