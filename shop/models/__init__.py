"""Экспортирует доменные модели приложения для регистрации в Django ORM"""

from shop.models.catalog import Category, Product
from shop.models.customer import Customer, CustomerProfile
from shop.models.order import OrderInfo, OrderItem, Promocode
from shop.models.review import Review
from shop.models.seller import ProductOffer, Seller, SellerRequisites
from shop.models.backup import BackupLog

__all__ = [
    'Category',
    'Product',
    'Customer',
    'CustomerProfile',
    'Seller',
    'SellerRequisites',
    'ProductOffer',
    'Promocode',
    'OrderInfo',
    'OrderItem',
    'Review',
    'BackupLog',
]
