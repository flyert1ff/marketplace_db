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
        PROMOCODE:         таблица промокодов
        ORDER_INFO:        таблица заказов
        ORDER_ITEM:        таблица позиций заказов
        REVIEW:            таблица отзывов покупателей
        BACKUP_LOG:        таблица логов отката
    """

    CATEGORY          = 'category'
    PRODUCT           = 'product'
    CUSTOMER          = 'customer'
    CUSTOMER_PROFILE  = 'customer_profile'
    SELLER            = 'seller'
    SELLER_REQUISITES = 'seller_requisites'
    PRODUCT_OFFER     = 'product_offer'
    PROMOCODE         = 'promocode'
    ORDER_INFO        = 'order_info'
    ORDER_ITEM        = 'order_item'
    REVIEW            = 'review'
    BACKUP_LOG        = 'backup_log'


class FieldNames:
    """Определяет имена полей моделей для построения индексов и ограничений

    Attributes:
        NAME:       поле наименования
        PRICE:      поле цены
        PRODUCT:    внешний ключ на товар
        SELLER:     внешний ключ на продавца
        ORDER_DATE: поле даты заказа
        STATUS:     поле статуса заказа
        RATING:     поле оценки
        ORDER:      внешний ключ на заказ
        OFFER:      внешний ключ на торговое предложение
        CUSTOMER:   внешний ключ на покупателя
    """

    NAME       = 'name'
    PRICE      = 'price'
    PRODUCT    = 'product'
    SELLER     = 'seller'
    ORDER_DATE = 'order_date'
    STATUS     = 'status'
    RATING     = 'rating'
    ORDER      = 'order'
    OFFER      = 'offer'
    CUSTOMER   = 'customer'


class RelatedNames:
    """Определяет имена обратных связей (related_name) для ORM

    Attributes:
        SUBCATEGORIES:      обратная связь для дочерних категорий
        PRODUCTS:           обратная связь для товаров
        PROFILE:            обратная связь для профиля покупателя
        REQUISITES:         обратная связь для реквизитов продавца
        OFFERS:             обратная связь для торговых предложений
        ORDER_ITEMS:        обратная связь для позиций заказа
        ORDERS:             обратная связь для заказов
        REVIEWS:            обратная связь для отзывов
        CUSTOMER_ACCOUNT    обратная связь для аккаунта клиента
        SELLER_ACCOUNT      обратная связь для аккаунта продавца
        BACKUP_LOGS         обратная связь для логов отката
    """

    SUBCATEGORIES    = 'subcategories'
    PRODUCTS         = 'products'
    PROFILE          = 'profile'
    REQUISITES       = 'requisites'
    OFFERS           = 'offers'
    ORDER_ITEMS      = 'order_items'
    ORDERS           = 'orders'
    REVIEWS          = 'reviews'
    CUSTOMER_ACCOUNT = 'customer_account'
    SELLER_ACCOUNT   = 'seller_account'
    BACKUP_LOGS      = 'backup_logs'


class ModelRefs:
    """Определяет строковые ссылки на модели для отложенного связывания

    Attributes:
        SELF:       ссылка модели на саму себя
        ORDER_ITEM: ссылка на модель позиции заказа
    """

    SELF       = 'self'
    ORDER_ITEM = 'OrderItem'


class ConstraintNames:
    """Определяет имена ограничений целостности на уровне СУБД

    Attributes:
        CHK_PROFILE_GENDER:         ограничение допустимых значений пола
        CHK_SELLER_RATING:          ограничение диапазона рейтинга продавца
        CHK_OFFER_PRICE:            ограничение положительной цены предложения
        CHK_OFFER_STOCK:            ограничение неотрицательного остатка
        UQ_OFFER_PRODUCT_SELLER:    уникальность пары товар-продавец
        CHK_PROMOCODE_DISCOUNT:     ограничение процента скидки промокода
        CHK_ORDER_TOTAL:            ограничение неотрицательной суммы заказа
        CHK_ORDER_STATUS:           ограничение допустимых статусов заказа
        CHK_ITEM_QUANTITY:          ограничение положительного количества в позиции
        CHK_ITEM_PRICE:             ограничение положительной цены покупки
        UQ_ORDER_ITEM:              уникальность пары заказ-предложение
        CHK_REVIEW_RATING:          ограничение диапазона оценки в отзыве
        UQ_REVIEW_CUSTOMER_PRODUCT: уникальность отзыва покупателя на товар
        CHK_PROMOCODE_USED_COUNT:   количество использованных промокодов
        CHK_BACKUP_TRIGGER:         ограничение на допустимый тип запуска 
        CHK_BACKUP_STATUS:          ограничение на допустимый статус  
        CHK_BACKUP_SIZE:            ограничение на допустимый размер   

    """

    CHK_PROFILE_GENDER         = 'chk_profile_valid_gender'
    CHK_SELLER_RATING          = 'chk_seller_rating_range'
    CHK_OFFER_PRICE            = 'chk_offer_price_positive'
    CHK_OFFER_STOCK            = 'chk_offer_stock_non_negative'
    UQ_OFFER_PRODUCT_SELLER    = 'uq_offer_product_seller'
    CHK_PROMOCODE_DISCOUNT     = 'chk_promocode_discount_range'
    CHK_ORDER_TOTAL            = 'chk_order_total_non_negative'
    CHK_ORDER_STATUS           = 'chk_order_valid_status'
    CHK_ITEM_QUANTITY          = 'chk_order_item_quantity_positive'
    CHK_ITEM_PRICE             = 'chk_order_item_price_positive'
    UQ_ORDER_ITEM              = 'uq_order_item_order_offer'
    CHK_REVIEW_RATING          = 'chk_review_rating_range'
    UQ_REVIEW_CUSTOMER_PRODUCT = 'uq_review_customer_product'
    CHK_PROMOCODE_USED_COUNT   = 'chk_promocode_used_count'
    CHK_BACKUP_TRIGGER         = 'chk_backup_valid_trigger'
    CHK_BACKUP_STATUS          = 'chk_backup_valid_status'
    CHK_BACKUP_SIZE            = 'chk_backup_size_non_negative'


class IndexNames:
    """Определяет имена пользовательских индексов базы данных

    Attributes:
        PRODUCT_NAME:          индекс для поиска товаров по названию
        OFFER_PRICE:           индекс для фильтрации предложений по цене
        ORDER_DATE:            индекс для фильтрации заказов по дате
        ORDER_STATUS_DATE:     составной индекс по статусу и дате заказа
        REVIEW_PRODUCT_RATING: составной индекс по товару и оценке
    """

    PRODUCT_NAME          = 'idx_product_name'
    OFFER_PRICE           = 'idx_offer_price'
    ORDER_DATE            = 'idx_order_date'
    ORDER_STATUS_DATE     = 'idx_order_status_date'
    REVIEW_PRODUCT_RATING = 'idx_review_product_rating'
