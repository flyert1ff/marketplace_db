"""Определяет маршруты веб-приложения магазина"""

from django.contrib.auth.views import LogoutView
from django.urls import path

from shop.views.order import (
    my_orders_view, place_order_view,
    pay_order_view, cancel_order_view,
)
from shop.views.catalog import catalog_list_view, product_detail_view, leave_review_view
from shop.views.importer import sample_csv_download_view, seller_import_view
from shop.views.reports import reports_dashboard_view
from shop.views.backup import backups_dashboard_view, backup_run_view
from shop.views.registration import admin_user_create_view, register_customer_view
from shop.views.seller import (
    seller_offers_view, offer_create_view,
    offer_delete_view, offer_edit_view,
    offer_create_with_product_view
)
from shop.views.catalog_mgmt import (
    promocode_delete_view, product_delete_view, 
    promocode_list_view, admin_catalog_view, 
    category_delete_view
)
from shop.constants.web import RouteNames, RoutePaths
from shop.views.auth import (
    ShopLoginView,
    ShopPasswordChangeView,
    home_view,
    user_list_view,
    user_toggle_block_view
)

urlpatterns = [
    path(RoutePaths.HOME,                     home_view,                        name=RouteNames.HOME),
    path(RoutePaths.LOGIN,                    ShopLoginView.as_view(),          name=RouteNames.LOGIN),
    path(RoutePaths.LOGOUT,                   LogoutView.as_view(),             name=RouteNames.LOGOUT),
    path(RoutePaths.PASSWORD_CHANGE,          ShopPasswordChangeView.as_view(), name=RouteNames.PASSWORD_CHANGE),
    path(RoutePaths.USER_LIST,                user_list_view,                   name=RouteNames.USER_LIST),
    path(RoutePaths.USER_TOGGLE,              user_toggle_block_view,           name=RouteNames.USER_TOGGLE),
    path(RoutePaths.CATALOG,                  catalog_list_view,                name=RouteNames.CATALOG),
    path(RoutePaths.PRODUCT_DETAIL,           product_detail_view,              name=RouteNames.PRODUCT_DETAIL),
    path(RoutePaths.ORDER_CREATE,             place_order_view,                 name=RouteNames.ORDER_CREATE),
    path(RoutePaths.MY_ORDERS,                my_orders_view,                   name=RouteNames.MY_ORDERS),
    path(RoutePaths.SELLER_OFFERS,            seller_offers_view,               name=RouteNames.SELLER_OFFERS),
    path(RoutePaths.SELLER_OFFER_CREATE,      offer_create_view,                name=RouteNames.SELLER_OFFER_CREATE),
    path(RoutePaths.SELLER_OFFER_EDIT,        offer_edit_view,                  name=RouteNames.SELLER_OFFER_EDIT),
    path(RoutePaths.SELLER_OFFER_DELETE,      offer_delete_view,                name=RouteNames.SELLER_OFFER_DELETE),
    path(RoutePaths.SELLER_IMPORT,            seller_import_view,               name=RouteNames.SELLER_IMPORT),
    path(RoutePaths.SELLER_IMPORT_SAMPLE,     sample_csv_download_view,         name=RouteNames.SELLER_IMPORT_SAMPLE),
    path(RoutePaths.REPORTS,                  reports_dashboard_view,           name=RouteNames.REPORTS),
    path(RoutePaths.BACKUPS,                  backups_dashboard_view,           name=RouteNames.BACKUPS),
    path(RoutePaths.BACKUP_RUN,               backup_run_view,                  name=RouteNames.BACKUP_RUN),
    path(RoutePaths.PROMOCODES,               promocode_list_view,              name=RouteNames.PROMOCODES),
    path(RoutePaths.PROMOCODE_DELETE,         promocode_delete_view,            name=RouteNames.PROMOCODE_DELETE),
    path(RoutePaths.ADMIN_CATALOG,            admin_catalog_view,               name=RouteNames.ADMIN_CATALOG),
    path(RoutePaths.CATEGORY_DELETE,          category_delete_view,             name=RouteNames.CATEGORY_DELETE),
    path(RoutePaths.PRODUCT_DELETE,           product_delete_view,              name=RouteNames.PRODUCT_DELETE),
    path(RoutePaths.SELLER_OFFER_NEW_PRODUCT, offer_create_with_product_view,   name=RouteNames.SELLER_OFFER_NEW_PRODUCT),
    path(RoutePaths.REGISTER,                 register_customer_view,           name=RouteNames.REGISTER),
    path(RoutePaths.USER_CREATE,              admin_user_create_view,           name=RouteNames.USER_CREATE),
    path(RoutePaths.ORDER_PAY,                pay_order_view,                   name=RouteNames.ORDER_PAY),
    path(RoutePaths.ORDER_CANCEL,             cancel_order_view,                name=RouteNames.ORDER_CANCEL),
    path(RoutePaths.PRODUCT_REVIEW,           leave_review_view,                name=RouteNames.PRODUCT_REVIEW),


]