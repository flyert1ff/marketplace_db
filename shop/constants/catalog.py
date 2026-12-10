"""Содержит константы параметров фильтрации, сортировки и пагинации каталога"""


class CatalogParams:
    """Определяет имена GET-параметров строки запроса каталога"""

    SEARCH    = 'q'
    CATEGORY  = 'category'
    MIN_PRICE = 'min_price'
    MAX_PRICE = 'max_price'
    SORT      = 'sort'
    PAGE      = 'page'


class CatalogLookups:
    """Определяет пути полей и ORM-лукапы для запросов каталога"""

    PRODUCT                = 'product'
    PRODUCT_CATEGORY       = 'product__category'
    SELLER                 = 'seller'
    CATEGORY               = 'category'
    CUSTOMER               = 'customer'
    PRODUCT_NAME_ICONTAINS = 'product__name__icontains'
    PRODUCT_DESC_ICONTAINS = 'product__description__icontains'
    CATEGORY_ID            = 'product__category_id'
    PARENT_CATEGORY_ID     = 'product__category__parent_id'
    PRICE_GTE              = 'price__gte'
    PRICE_LTE              = 'price__lte'
    ORDER_NAME             = 'name'
    ORDER_PRICE_ASC        = 'price'
    ORDER_CREATED_DESC     = '-created_at'


class CatalogSortConfig:
    """Определяет белый список допустимых ключей сортировки каталога"""

    PRICE_ASC     = 'price_asc'
    PRICE_DESC    = 'price_desc'
    NAME_ASC      = 'name_asc'
    RATING_DESC   = 'rating_desc'
    DEFAULT_KEY   = PRICE_ASC
    DEFAULT_ORDER = 'price'

    MAPPING = {
        PRICE_ASC:   'price',
        PRICE_DESC:  '-price',
        NAME_ASC:    'product__name',
        RATING_DESC: '-seller__rating',
    }

    CHOICES = (
        (PRICE_ASC,   'Сначала дешевле'),
        (PRICE_DESC,  'Сначала дороже'),
        (NAME_ASC,    'По названию (А-Я)'),
        (RATING_DESC, 'По рейтингу продавца'),
    )


class CatalogConfig:
    """Определяет настройки отображения списка каталога"""

    PAGE_SIZE = 12