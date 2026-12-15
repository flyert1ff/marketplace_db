"""Содержит константы управления промокодами, категориями и карточками товаров"""


class PromoFormFields:
    """Определяет имена полей формы создания промокода"""

    CODE             = 'code'
    DISCOUNT_PERCENT = 'discount_percent'
    VALID_UNTIL      = 'valid_until'


class CategoryFormFields:
    """Определяет имена полей формы создания категории"""

    NAME   = 'name'
    PARENT = 'parent'


class ProductFormFields:
    """Определяет имена полей формы создания карточки товара"""

    CATEGORY    = 'category'
    NAME        = 'name'
    DESCRIPTION = 'description'


class SellerNewProductFields:
    """Определяет имена полей совмещенной формы нового товара и предложения"""

    CATEGORY       = 'category'
    NAME           = 'name'
    DESCRIPTION    = 'description'
    PRICE          = 'price'
    STOCK_QUANTITY = 'stock_quantity'


class CatalogMgmtActions:
    """Определяет типы POST-действий на странице управления справочниками"""

    ACTION          = 'action'
    CREATE_CATEGORY = 'create_category'
    CREATE_PRODUCT  = 'create_product'


class CatalogMgmtFormats:
    """Определяет форматы ввода и виджеты форм"""

    DATETIME_LOCAL_TYPE    = 'datetime-local'
    DATETIME_INPUT_FORMATS = ('%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M')
    TEXTAREA_ROWS          = 3


class CatalogMgmtQueries:
    """Определяет параметры сортировки и связей при выводе справочников"""

    ORDER_VALID_UNTIL_DESC = '-valid_until'
    ORDER_NAME             = 'name'
    ORDER_ID_DESC          = '-id'
    PARENT                 = 'parent'
    CATEGORY               = 'category'
    PRODUCTS_LIMIT         = 50


class CatalogMgmtLabels:
    """Определяет заголовки страниц и подписи полей форм"""

    TITLE_NEW_PRODUCT_OFFER = 'Создать новый товар и торговое предложение'
    LABEL_CATEGORY          = 'Категория'
    LABEL_PRODUCT_NAME      = 'Название товара'
    LABEL_DESCRIPTION       = 'Описание товара'
    LABEL_PRICE             = 'Цена (руб.)'
    LABEL_STOCK             = 'Остаток на складе'
    EMPTY_CHOICE_OPTION     = '— Выберите значение —'
    NO_PARENT_CATEGORY      = '— Корневая категория —'


class CatalogMgmtMessages:
    """Определяет уведомления и сообщения об ошибках целостности справочников"""

    PROMO_CREATED           = 'Промокод {code} успешно создан'
    PROMO_DELETED           = 'Промокод {code} удален'
    PROMO_DUPLICATE         = 'Промокод с таким кодом уже существует'
    PROMO_NOT_FOUND         = 'Промокод не найден'
    CATEGORY_CREATED        = 'Категория «{name}» успешно добавлена'
    CATEGORY_DELETED        = 'Категория удалена'
    CATEGORY_DUPLICATE      = 'Категория с таким названием уже существует'
    CATEGORY_RESTRICTED     = 'Нельзя удалить категорию: в ней есть товары или подкатегории'
    CATEGORY_NOT_FOUND      = 'Категория не найдена'
    PRODUCT_CREATED         = 'Товар «{name}» добавлен в каталог'
    PRODUCT_DELETED         = 'Товар удален'
    PRODUCT_RESTRICTED      = 'Нельзя удалить товар: на него существуют торговые предложения или отзывы'
    PRODUCT_NOT_FOUND       = 'Товар не найден'
    NEW_PRODUCT_OFFER_DONE  = 'Новый товар и ваше предложение успешно опубликованы'
    DB_CONSTRAINT_ERROR     = 'Данные отклонены СУБД из-за нарушения ограничений целостности'