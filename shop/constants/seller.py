"""Содержит константы управления торговыми предложениями продавца"""

from decimal import Decimal


class SellerParams:
    """Определяет имена GET-параметров поиска и пагинации кабинета продавца"""

    SEARCH = 'q'
    PAGE   = 'page'


class SellerLookups:
    """Определяет ORM-лукапы и поля сортировки для запросов продавца"""

    PRODUCT                = 'product'
    PRODUCT_CATEGORY       = 'product__category'
    PRODUCT_NAME_ICONTAINS = 'product__name__icontains'
    ORDER_PRODUCT_NAME     = 'product__name'
    ORDER_NAME             = 'name'


class SellerFormFields:
    """Определяет имена полей форм создания и редактирования предложения"""

    PRODUCT        = 'product'
    PRICE          = 'price'
    STOCK_QUANTITY = 'stock_quantity'


class SellerLimits:
    """Определяет граничные значения валидации форм и размер страницы"""

    MIN_PRICE = Decimal('0.01')
    MIN_STOCK = 0
    PAGE_SIZE = 12


class SellerMessages:
    """Определяет сообщения об успешных операциях и ошибках целостности"""

    SELLER_REQUIRED         = 'Для управления предложениями учетная запись должна быть привязана к магазину'
    OFFER_NOT_FOUND         = 'Торговое предложение не найдено или принадлежит другому продавцу'
    DUPLICATE_OFFER         = 'У вашего магазина уже существует предложение на выбранный товар'
    DB_CONSTRAINT_ERROR     = 'Данные отклонены СУБД из-за нарушения ограничений целостности'
    OFFER_DELETE_RESTRICTED = 'Нельзя удалить предложение, так как по нему уже оформлены заказы'
    OFFER_CREATED           = 'Торговое предложение успешно добавлено'
    OFFER_UPDATED           = 'Торговое предложение успешно обновлено'
    OFFER_DELETED           = 'Торговое предложение успешно удалено'


class SellerLabels:
    """Определяет заголовки страниц форм продавца"""

    TITLE_CREATE = 'Добавить торговое предложение'
    TITLE_EDIT   = 'Редактировать торговое предложение'