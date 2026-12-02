"""Экспортирует доменные модели приложения для регистрации в Django ORM"""

from shop.models.catalog import Category, Product
from shop.models.customer import Customer, CustomerProfile

__all__ = [
    'Category',
    'Product',
    'Customer',
    'CustomerProfile',
]
