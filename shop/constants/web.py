"""Содержит константы маршрутов, шаблонов, ключей контекста и сообщений интерфейса"""

from decimal import Decimal

class RoutePaths:
    """Определяет URL-пути веб-интерфейса приложения"""

    HOME                     = ''
    LOGIN                    = 'login/'
    LOGOUT                   = 'logout/'
    PASSWORD_CHANGE          = 'password-change/'
    USER_LIST                = 'users/'
    USER_TOGGLE              = 'users/<int:user_id>/toggle/'
    CATALOG                  = 'catalog/'
    PRODUCT_DETAIL           = 'products/<int:product_id>/'
    ORDER_CREATE             = 'offers/<int:offer_id>/buy/'
    MY_ORDERS                = 'my-orders/'
    SELLER_OFFERS            = 'seller/offers/'
    SELLER_OFFER_CREATE      = 'seller/offers/create/'
    SELLER_OFFER_EDIT        = 'seller/offers/<int:offer_id>/edit/'
    SELLER_OFFER_DELETE      = 'seller/offers/<int:offer_id>/delete/'
    SELLER_IMPORT            = 'seller/import/'
    SELLER_IMPORT_SAMPLE     = 'seller/import/sample/'
    REPORTS                  = 'reports/'
    BACKUPS                  = 'backups/'
    BACKUP_RUN               = 'backups/run/'
    PROMOCODES               = 'promocodes/'
    PROMOCODE_DELETE         = 'promocodes/<int:promo_id>/delete/'
    ADMIN_CATALOG            = 'manage-catalog/'
    CATEGORY_DELETE          = 'manage-catalog/categories/<int:cat_id>/delete/'
    PRODUCT_DELETE           = 'manage-catalog/products/<int:prod_id>/delete/'
    SELLER_OFFER_NEW_PRODUCT = 'seller/offers/new-product/'
    REGISTER                 = 'register/'
    USER_CREATE              = 'users/create/'
    ORDER_PAY                = 'orders/<int:order_id>/pay/'
    ORDER_CANCEL             = 'orders/<int:order_id>/cancel/'
    PRODUCT_REVIEW           = 'products/<int:product_id>/review/'

class RouteNames:
    """Определяет именованные маршруты Django для шаблонов и редиректов"""

    HOME                     = 'home'
    LOGIN                    = 'login'
    LOGOUT                   = 'logout'
    PASSWORD_CHANGE          = 'password_change'
    USER_LIST                = 'user_list'
    USER_TOGGLE              = 'user_toggle'
    CATALOG                  = 'catalog'
    PRODUCT_DETAIL           = 'product_detail'
    ORDER_CREATE             = 'order_create'
    MY_ORDERS                = 'my_orders'
    SELLER_OFFERS            = 'seller_offers'
    SELLER_OFFER_CREATE      = 'seller_offer_create'
    SELLER_OFFER_EDIT        = 'seller_offer_edit'
    SELLER_OFFER_DELETE      = 'seller_offer_delete'
    SELLER_IMPORT            = 'seller_import'
    SELLER_IMPORT_SAMPLE     = 'seller_import_sample'
    REPORTS                  = 'reports'
    BACKUPS                  = 'backups'
    BACKUP_RUN               = 'backup_run'
    PROMOCODES               = 'promocodes'
    PROMOCODE_DELETE         = 'promocode_delete'
    ADMIN_CATALOG            = 'admin_catalog'
    CATEGORY_DELETE          = 'category_delete'
    PRODUCT_DELETE           = 'product_delete'
    SELLER_OFFER_NEW_PRODUCT = 'seller_offer_new_product'
    REGISTER                 = 'register'
    USER_CREATE              = 'user_create'
    ORDER_PAY                = 'order_pay'
    ORDER_CANCEL             = 'order_cancel'
    PRODUCT_REVIEW           = 'product_review'




class TemplatePaths:
    """Определяет пути к HTML-шаблонам приложения"""

    BASE            = 'shop/base.html'
    HOME            = 'shop/home.html'
    LOGIN           = 'shop/login.html'
    PASSWORD_CHANGE = 'shop/password_change.html'
    USER_LIST       = 'shop/user_list.html'
    FORBIDDEN       = '403.html'
    CATALOG_LIST    = 'shop/catalog_list.html'
    PRODUCT_DETAIL  = 'shop/product_detail.html'
    MY_ORDERS       = 'shop/my_orders.html'
    SELLER_OFFERS   = 'shop/seller_offers.html'
    OFFER_FORM      = 'shop/offer_form.html'
    SELLER_IMPORT   = 'shop/seller_import.html'
    REPORTS         = 'shop/reports.html'
    BACKUPS         = 'shop/backups.html'
    PROMOCODES      = 'shop/promocodes.html'
    ADMIN_CATALOG   = 'shop/admin_catalog.html'
    REGISTER        = 'shop/register.html'
    USER_CREATE     = 'shop/user_create.html'


class ContextKeys:
    """Определяет ключи словарей контекста, передаваемых в шаблоны"""

    USER_ROLE            = 'user_role'
    ROLE_NAMES           = 'role_names'
    USERS                = 'users'
    PAGE_OBJ             = 'page_obj'
    CATEGORIES           = 'categories'
    PRODUCT              = 'product'
    OFFERS               = 'offers'
    REVIEWS              = 'reviews'
    FILTERS              = 'filters'
    SORT_OPTIONS         = 'sort_options'
    ORDERS               = 'orders'
    FORM                 = 'form'
    PAGE_TITLE           = 'page_title'
    OFFER                = 'offer'
    SEARCH_QUERY         = 'search_query'
    IMPORT_REPORT        = 'import_report'
    REPORT_LIST          = 'report_list'
    ACTIVE_REPORT_KEY    = 'active_report_key'
    REPORT_DATA          = 'report_data'
    REPORT_PARAMS        = 'report_params'
    BACKUP_LOGS          = 'backup_logs'
    BACKUP_FAILED_EXISTS = 'backup_failed_exists'
    PROMOCODES           = 'promocodes'
    PROMO_FORM           = 'promo_form'
    CATEGORY_FORM        = 'category_form'
    PRODUCT_FORM         = 'product_form'
    PRODUCTS             = 'products'
    CAT_EXTRA            = 'cat_extra'
    PROD_EXTRA           = 'prod_extra'
    STATS                = 'stats'
    REVIEW_FORM          = 'review_form'


class UserQueryFields:
    """Определяет имена полей модели User для выборок и сортировки"""

    USERNAME = 'username'
    GROUPS   = 'groups'


class WebMessages:
    """Определяет уведомления и сообщения об ошибках для пользователя"""

    ACCOUNT_BLOCKED  = 'Ваша учетная запись заблокирована администратором'
    PASSWORD_CHANGED = 'Пароль успешно изменен'
    USER_ACTIVATED   = 'Учетная запись пользователя разблокирована'
    USER_DEACTIVATED = 'Учетная запись пользователя заблокирована'
    ACCESS_DENIED    = 'Недостаточно прав для доступа к разделу'

class PaginationParams:
    """Определяет имена GET-параметров постраничного вывода"""

    PAGE      = 'page'
    CAT_PAGE  = 'cat_page'
    PROD_PAGE = 'prod_page'


class PaginationConfig:
    """Определяет количество элементов на одной странице списков"""

    DEFAULT_PAGE_SIZE = 10
    ORDERS_PAGE_SIZE  = 5