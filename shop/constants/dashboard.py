"""Содержит константы агрегации статистики для ролевых дашбордов"""


class DashboardFields:
    """Определяет имена полей моделей и аннотаций для агрегатных запросов"""

    ID                = 'id'
    TOTAL_AMOUNT      = 'total_amount'
    STOCK_QUANTITY    = 'stock_quantity'
    QUANTITY          = 'quantity'
    PRICE_AT_PURCHASE = 'price_at_purchase'
    OFFER_SELLER      = 'offer__seller'
    ORDER_STATUS      = 'order__status'
    CREATED_AT_DESC   = '-created_at'
    DECIMAL_PLACES    = 2
    DECIMAL_DIGITS    = 14


class DashboardKeys:
    """Определяет ключи словаря статистики, передаваемого в шаблон главной страницы"""

    PRODUCTS_COUNT   = 'products_count'
    ORDERS_COUNT     = 'orders_count'
    TOTAL_REVENUE    = 'total_revenue'
    ACTIVE_USERS     = 'active_users'
    BACKUP_OK        = 'backup_ok'
    OFFERS_COUNT     = 'offers_count'
    TOTAL_STOCK      = 'total_stock'
    SOLD_ITEMS       = 'sold_items'
    SELLER_REVENUE   = 'seller_revenue'
    SELLER_RATING    = 'seller_rating'
    MY_ORDERS_COUNT  = 'my_orders_count'
    MY_SPENT         = 'my_spent'
    MY_REVIEWS_COUNT = 'my_reviews_count'