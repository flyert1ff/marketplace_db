"""Содержит константы параметров генерации тестовых данных"""

from decimal import Decimal


class SeedCounts:
    """Определяет количество генерируемых записей по сущностям

    Attributes:
        ROOT_CATEGORIES:  число корневых категорий
        CHILD_CATEGORIES: число дочерних подкатегорий
        PRODUCTS:         число карточек товаров
        SELLERS:          число продавцов
        OFFERS:           число торговых предложений
        CUSTOMERS:        число покупателей
        PROMOCODES:       число промокодов
        ORDERS:           число заказов (не менее 1000 по методичке)
        REVIEWS:          число отзывов (не менее 1000 по методичке)
        MIN_ORDER_ITEMS:  минимум позиций в одном заказе
        MAX_ORDER_ITEMS:  максимум позиций в одном заказе
        MIN_ITEM_QTY:     минимальное количество товара в позиции
        MAX_ITEM_QTY:     максимальное количество товара в позиции
        HISTORY_DAYS:     глубина истории дат заказов и отзывов в днях
        BATCH_SIZE:       размер пакета для массовой вставки bulk_create
    """

    ROOT_CATEGORIES  = 5
    CHILD_CATEGORIES = 10
    PRODUCTS         = 100
    SELLERS          = 25
    OFFERS           = 250
    CUSTOMERS        = 300
    PROMOCODES       = 15
    ORDERS           = 1200
    REVIEWS          = 1100
    MIN_ORDER_ITEMS  = 1
    MAX_ORDER_ITEMS  = 4
    MIN_ITEM_QTY     = 1
    MAX_ITEM_QTY     = 5
    HISTORY_DAYS     = 180
    BATCH_SIZE       = 500


class SeedBounds:
    """Определяет диапазоны случайных значений при генерации данных

    Attributes:
        PRICE_MIN:            минимальная цена предложения
        PRICE_MAX:            максимальная цена предложения
        STOCK_MIN:            минимальный остаток на складе
        STOCK_MAX:            максимальный остаток на складе
        SELLER_RATING_TENTHS: границы рейтинга продавца в десятых долях (35..50 -> 3.5..5.0)
        DISCOUNT_MIN:         минимальный процент скидки промокода
        DISCOUNT_MAX:         максимальный процент скидки промокода
        PROMO_VALID_MIN_DAYS: минимальный срок действия промокода в днях
        PROMO_VALID_MAX_DAYS: максимальный срок действия промокода в днях
        PROMO_CHANCE:         вероятность применения промокода к заказу
        COMMENT_CHANCE:       вероятность наличия текста в отзыве
        BIRTH_AGE_MIN:        минимальный возраст покупателя
        BIRTH_AGE_MAX:        максимальный возраст покупателя
    """

    PRICE_MIN            = 250
    PRICE_MAX            = 45000
    STOCK_MIN            = 5
    STOCK_MAX            = 250
    SELLER_RATING_TENTHS = (35, 50)
    DISCOUNT_MIN         = 5
    DISCOUNT_MAX         = 40
    PROMO_VALID_MIN_DAYS = 10
    PROMO_VALID_MAX_DAYS = 90
    PROMO_CHANCE         = 0.25
    COMMENT_CHANCE       = 0.70
    BIRTH_AGE_MIN        = 18
    BIRTH_AGE_MAX        = 65


class SeedFormats:
    """Определяет шаблоны и локализацию генератора тестовых данных"""

    LOCALE          = 'ru_RU'
    INN_PATTERN     = '############'
    ACCOUNT_PATTERN = '40702810############'
    PHONE_PATTERN   = '+79#########'
    UNIQUE_TITLE    = '{title} #{index}'
    SELLER_EMAIL    = 'shop_{index}@example.com'
    CUSTOMER_EMAIL  = 'client_{index}@example.com'
    PROMO_CODE      = 'SALE{index}_{discount}'
    DECIMAL_QUANT   = Decimal('0.01')
    TEN_DECIMAL     = Decimal('10')
    PERCENT_BASE    = Decimal('100')
    SECONDS_PER_DAY = 86400


class SeedFields:
    """Определяет имена обновляемых полей при пакетном сохранении"""

    TOTAL_AMOUNT = 'total_amount'
    ORDER_DATE   = 'order_date'
    CREATED_AT   = 'created_at'


class SeedMessages:
    """Определяет служебные сообщения команды генерации данных"""

    HELP_TEXT      = 'Наполняет базу данных правдоподобными тестовыми данными через Faker'
    ALREADY_SEEDED = 'База данных уже содержит заказы, повторное наполнение пропущено'
    SUCCESS        = 'Успешно сгенерировано: заказов — {orders}, позиций — {items}, отзывов — {reviews}'