"""Регистрирует доменные модели приложения в панели администратора Django"""

from django.contrib import admin

from shop.models import (
    Category,
    Customer,
    CustomerProfile,
    OrderInfo,
    OrderItem,
    Product,
    ProductOffer,
    Promocode,
    Review,
    Seller,
    SellerRequisites,
)

admin.site.register([
    Category,
    Product,
    Customer,
    CustomerProfile,
    Seller,
    SellerRequisites,
    ProductOffer,
    Promocode,
    OrderInfo,
    OrderItem,
    Review,
])
