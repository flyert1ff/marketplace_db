"""Определяет маршруты веб-приложения магазина"""

from django.contrib.auth.views import LogoutView
from django.urls import path

from shop.views.order import my_orders_view, place_order_view
from shop.views.catalog import catalog_list_view, product_detail_view
from shop.constants.web import RouteNames, RoutePaths
from shop.views.auth import (
    ShopLoginView,
    ShopPasswordChangeView,
    home_view,
    user_list_view,
    user_toggle_block_view
)

urlpatterns = [
    path(RoutePaths.HOME,            home_view,                        name=RouteNames.HOME),
    path(RoutePaths.LOGIN,           ShopLoginView.as_view(),          name=RouteNames.LOGIN),
    path(RoutePaths.LOGOUT,          LogoutView.as_view(),             name=RouteNames.LOGOUT),
    path(RoutePaths.PASSWORD_CHANGE, ShopPasswordChangeView.as_view(), name=RouteNames.PASSWORD_CHANGE),
    path(RoutePaths.USER_LIST,       user_list_view,                   name=RouteNames.USER_LIST),
    path(RoutePaths.USER_TOGGLE,     user_toggle_block_view,           name=RouteNames.USER_TOGGLE),
    path(RoutePaths.CATALOG,         catalog_list_view,                name=RouteNames.CATALOG),
    path(RoutePaths.PRODUCT_DETAIL,  product_detail_view,              name=RouteNames.PRODUCT_DETAIL),
    path(RoutePaths.ORDER_CREATE,    place_order_view,                 name=RouteNames.ORDER_CREATE),
    path(RoutePaths.MY_ORDERS,       my_orders_view,                   name=RouteNames.MY_ORDERS),
    

]