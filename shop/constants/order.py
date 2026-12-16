"""Содержит константы бизнес-логики оформления и просмотра заказов"""

from decimal import Decimal


class OrderParams:
    """Определяет имена POST-параметров формы оформления заказа"""

    QUANTITY   = 'quantity'
    PROMO_CODE = 'promo_code'


class OrderFields:
    """Определяет имена обновляемых полей при транзакционном оформлении заказа"""

    USED_COUNT     = 'used_count'
    STOCK_QUANTITY = 'stock_quantity'


class OrderLookups:
    """Определяет ORM-лукапы и пути предзагрузки для запросов заказов"""

    CODE_IEXACT               = 'code__iexact'
    ORDER_DATE_DESC           = '-order_date'
    PROMOCODE                 = 'promocode'
    ITEMS_OFFER_PRODUCT       = 'order_items__offer__product'
    ITEMS_OFFER_SELLER        = 'order_items__offer__seller'


class OrderMath:
    """Определяет числовые параметры расчета стоимости заказа"""

    MIN_QUANTITY  = 1
    ONE_INCREMENT = 1
    PERCENT_BASE  = Decimal('100')
    DECIMAL_QUANT = Decimal('0.01')


class OrderMessages:
    """Определяет сообщения об успешном оформлении и ошибках заказа"""

    CUSTOMER_REQUIRED       = 'Для оформления заказа учетная запись должна быть связана с профилем покупателя'
    INVALID_QUANTITY        = 'Укажите корректное целое количество товара больше нуля'
    OFFER_NOT_FOUND         = 'Выбранное торговое предложение не найдено'
    INSUFFICIENT_STOCK      = 'Недостаточно товара на складе (доступно: {available} шт)'
    PROMO_NOT_FOUND         = 'Указанный промокод не найден'
    PROMO_EXPIRED           = 'Срок действия промокода истек'
    DB_INTEGRITY_ERROR      = 'Операция отклонена базой данных из-за нарушения ограничений целостности'
    ORDER_CREATED           = 'Заказ №{order_id} успешно оформлен на сумму {total} ₽'
    MAX_QTY_EXCEEDED        = 'Максимальное количество товара в одном заказе — {max_qty} шт'
    DB_DATA_OVERFLOW        = 'Введены слишком большие числовые значения для базы данных'
    ORDER_NOT_FOUND         = 'Заказ не найден или принадлежит другому покупателю'
    ORDER_CANNOT_BE_CHANGED = 'Изменить статус можно только для неоплаченного заказа'
    ORDER_PAID              = 'Заказ №{order_id} успешно оплачен'
    ORDER_CANCELLED         = 'Заказ №{order_id} отменен, товары возвращены на склад'
