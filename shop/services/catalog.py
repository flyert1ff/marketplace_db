"""Содержит сервисный слой выборки, фильтрации и сортировки каталога товаров"""

from decimal import Decimal

from django.db.models import Q, QuerySet
from django.shortcuts import get_object_or_404

from shop.constants.catalog import CatalogLookups, CatalogSortConfig
from shop.models import Category, Product, ProductOffer, Review


class CatalogService:
    """Инкапсулирует операции чтения каталога, фильтрации и детализации товаров"""

    @staticmethod
    def get_categories() -> QuerySet[Category]:
        """Возвращает отсортированный список всех категорий каталога

        Returns:
            набор объектов Category, отсортированный по имени
        """
        return Category.objects.order_by(CatalogLookups.ORDER_NAME)

    @staticmethod
    def get_filtered_offers(
        search_query: str = '',
        category_id: int | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
        sort_key: str = CatalogSortConfig.DEFAULT_KEY,
    ) -> QuerySet[ProductOffer]:
        """Формирует оптимизированную выборку торговых предложений по заданным фильтрам

        Args:
            search_query: строка поиска по названию или описанию товара
            category_id:  идентификатор выбранной категории (включая подкатегории)
            min_price:    нижняя граница цены
            max_price:    верхняя граница цены
            sort_key:     ключ сортировки из белого списка CatalogSortConfig

        Returns:
            набор объектов ProductOffer со связанными товарами, категориями и продавцами
        """
        queryset = ProductOffer.objects.select_related(
            CatalogLookups.PRODUCT,
            CatalogLookups.PRODUCT_CATEGORY,
            CatalogLookups.SELLER,
        )

        if search_query:
            queryset = queryset.filter(
                Q(**{CatalogLookups.PRODUCT_NAME_ICONTAINS: search_query})
                | Q(**{CatalogLookups.PRODUCT_DESC_ICONTAINS: search_query})
            )

        if category_id is not None:
            queryset = queryset.filter(
                Q(**{CatalogLookups.CATEGORY_ID: category_id})
                | Q(**{CatalogLookups.PARENT_CATEGORY_ID: category_id})
            )

        if min_price is not None:
            queryset = queryset.filter(**{CatalogLookups.PRICE_GTE: min_price})

        if max_price is not None:
            queryset = queryset.filter(**{CatalogLookups.PRICE_LTE: max_price})

        order_field = CatalogSortConfig.MAPPING.get(sort_key, CatalogSortConfig.DEFAULT_ORDER)
        return queryset.order_by(order_field)

    @staticmethod
    def get_product_detail(
        product_id: int,
    ) -> tuple[Product, QuerySet[ProductOffer], QuerySet[Review]]:
        """Возвращает карточку товара вместе с предложениями продавцов и отзывами

        Args:
            product_id: первичный ключ товара

        Returns:
            кортеж из объекта Product, списка его предложений и списка отзывов
        """
        product = get_object_or_404(
            Product.objects.select_related(CatalogLookups.CATEGORY),
            pk=product_id,
        )
        offers = (
            ProductOffer.objects
            .select_related(CatalogLookups.SELLER)
            .filter(product=product)
            .order_by(CatalogLookups.ORDER_PRICE_ASC)
        )
        reviews = (
            Review.objects
            .select_related(CatalogLookups.CUSTOMER)
            .filter(product=product)
            .order_by(CatalogLookups.ORDER_CREATED_DESC)
        )
        return product, offers, reviews