"""Содержит сервисный слой управления промокодами, категориями и товарами"""

from datetime import datetime

from django.db import IntegrityError, transaction, DataError
from django.db.models import QuerySet

from shop.constants.catalog_mgmt import CatalogMgmtMessages, CatalogMgmtQueries
from shop.models import Category, Product, Promocode


class CatalogAdminService:
    """Инкапсулирует операции администратора по ведению справочников и промокодов"""

    @staticmethod
    def get_promocodes() -> QuerySet[Promocode]:
        """Возвращает список всех промокодов, отсортированных по сроку действия

        Returns:
            набор объектов Promocode
        """
        return Promocode.objects.order_by(CatalogMgmtQueries.ORDER_VALID_UNTIL_DESC)

    @staticmethod
    @transaction.atomic
    def create_promocode(code: str, discount_percent: int, valid_until: datetime) -> Promocode:
        """Создает новый промокод с проверкой уникальности и ограничений БД

        Args:
            code:             символьный код промокода
            discount_percent: размер скидки в процентах
            valid_until:      дата и время окончания действия

        Returns:
            созданный объект Promocode

        Raises:
            ValueError: при дубликате кода или нарушении ограничений CHECK
        """
        normalized_code = code.strip().upper()
        if Promocode.objects.filter(code__iexact=normalized_code).exists():
            raise ValueError(CatalogMgmtMessages.PROMO_DUPLICATE)

        try:
            return Promocode.objects.create(
                code=normalized_code,
                discount_percent=discount_percent,
                valid_until=valid_until,
            )
        except (IntegrityError, DataError) as err:
            raise ValueError(CatalogMgmtMessages.DB_CONSTRAINT_ERROR) from err

    @staticmethod
    @transaction.atomic
    def delete_promocode(promo_id: int) -> str:
        """Удаляет промокод (в связанных заказах ссылка сбрасывается в NULL)

        Args:
            promo_id: идентификатор удаляемого промокода

        Returns:
            строковый код удаленного промокода

        Raises:
            ValueError: если промокод не найден
        """
        promo = Promocode.objects.filter(pk=promo_id).first()
        if promo is None:
            raise ValueError(CatalogMgmtMessages.PROMO_NOT_FOUND)

        code = promo.code
        promo.delete()
        return code

    @staticmethod
    def get_categories() -> QuerySet[Category]:
        """Возвращает все категории со связанными родителями без N+1

        Returns:
            набор объектов Category
        """
        return Category.objects.select_related(CatalogMgmtQueries.PARENT).order_by(
            CatalogMgmtQueries.ORDER_NAME
        )

    @staticmethod
    @transaction.atomic
    def create_category(name: str, parent: Category | None) -> Category:
        """Создает новую категорию в иерархии каталога

        Args:
            name:   название категории
            parent: необязательная родительская категория

        Returns:
            созданный объект Category

        Raises:
            ValueError: при дублировании названия категории
        """
        clean_name = name.strip()
        if Category.objects.filter(name__iexact=clean_name).exists():
            raise ValueError(CatalogMgmtMessages.CATEGORY_DUPLICATE)

        try:
            return Category.objects.create(name=clean_name, parent=parent)
        except (IntegrityError, DataError) as err:
            raise ValueError(CatalogMgmtMessages.DB_CONSTRAINT_ERROR) from err

    @staticmethod
    @transaction.atomic
    def delete_category(category_id: int) -> None:
        """Удаляет категорию с перехватом ограничения ON DELETE RESTRICT

        Args:
            category_id: идентификатор категории


        Raises:
            ValueError: если категория не найдена или содержит товары/подкатегории
        """
        category = Category.objects.filter(pk=category_id).first()
        if category is None:
            raise ValueError(CatalogMgmtMessages.CATEGORY_NOT_FOUND)
        try:
            category.delete()
        except (IntegrityError, DataError) as err:
            raise ValueError(CatalogMgmtMessages.CATEGORY_RESTRICTED) from err

    @staticmethod
    def get_recent_products() -> QuerySet[Product]:
        """Возвращает последние карточки товаров вместе с категориями

        Returns:
            набор объектов Product
        """
        return (
            Product.objects
            .select_related(CatalogMgmtQueries.CATEGORY)
            .order_by(CatalogMgmtQueries.ORDER_ID_DESC)
        )

    @staticmethod
    @transaction.atomic
    def create_product(category: Category, name: str, description: str) -> Product:
        """Создает новую карточку товара в каталоге

        Args:
            category:    целевая категория
            name:        название товара
            description: описание товара

        Returns:
            созданный объект Product
        """
        return Product.objects.create(
            category=category,
            name=name.strip(),
            description=description.strip(),
        )

    @staticmethod
    @transaction.atomic
    def delete_product(product_id: int) -> None:
        """Удаляет карточку товара с перехватом ограничения ON DELETE RESTRICT

        Args:
            product_id: идентификатор товара

        Raises:
            ValueError: если товар не найден или используется в предложениях/отзывах
        """
        product = Product.objects.filter(pk=product_id).first()
        if product is None:
            raise ValueError(CatalogMgmtMessages.PRODUCT_NOT_FOUND)
        try:
            product.delete()
        except (IntegrityError, DataError) as err:
            raise ValueError(CatalogMgmtMessages.PRODUCT_RESTRICTED) from err
