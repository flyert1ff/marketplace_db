"""Содержит сервисный слой CRUD-операций продавца с защитой от IDOR"""

from decimal import Decimal

from django.contrib.auth.models import AbstractBaseUser
from django.db import IntegrityError, transaction, DataError
from django.db.models import QuerySet

from shop.constants.seller import SellerLookups, SellerMessages
from shop.models import (
    Product, ProductOffer,
    Seller, Category
)


class SellerOfferService:
    """Инкапсулирует операции управления торговыми предложениями магазина"""

    @staticmethod
    def get_seller_for_user(user: AbstractBaseUser) -> Seller:
        """Возвращает объект магазина, привязанный к учетной записи пользователя

        Args:
            user: аутентифицированный пользователь с ролью продавца

        Returns:
            связанный объект Seller

        Raises:
            ValueError: если к пользователю не привязан магазин
        """
        seller = Seller.objects.filter(user=user).first()
        if seller is None:
            raise ValueError(SellerMessages.SELLER_REQUIRED)
        return seller

    @staticmethod
    def get_seller_offers(user: AbstractBaseUser, search_query: str = '') -> QuerySet[ProductOffer]:
        """Возвращает список торговых предложений текущего продавца без проблемы N+1

        Args:
            user:         аутентифицированный пользователь-продавец
            search_query: строка фильтрации по наименованию товара

        Returns:
            набор предложений магазина со связанными товарами и категориями
        """
        seller   = SellerOfferService.get_seller_for_user(user)
        queryset = ProductOffer.objects.select_related(
            SellerLookups.PRODUCT,
            SellerLookups.PRODUCT_CATEGORY,
        ).filter(seller=seller)

        if search_query:
            queryset = queryset.filter(**{SellerLookups.PRODUCT_NAME_ICONTAINS: search_query})

        return queryset.order_by(SellerLookups.ORDER_PRODUCT_NAME)

    @staticmethod
    def get_own_offer(user: AbstractBaseUser, offer_id: int) -> ProductOffer:
        """Находит предложение строго среди записей текущего продавца (защита от IDOR)

        Args:
            user:     аутентифицированный пользователь-продавец
            offer_id: идентификатор торгового предложения

        Returns:
            объект ProductOffer, принадлежащий магазину пользователя

        Raises:
            ValueError: если предложение не найдено или принадлежит другому продавцу
        """
        seller = SellerOfferService.get_seller_for_user(user)
        offer  = (
            ProductOffer.objects
            .select_related(SellerLookups.PRODUCT)
            .filter(pk=offer_id, seller=seller)
            .first()
        )
        if offer is None:
            raise ValueError(SellerMessages.OFFER_NOT_FOUND)
        return offer

    @staticmethod
    @transaction.atomic
    def create_offer(
        user: AbstractBaseUser,
        product: Product,
        price: Decimal,
        stock_quantity: int,
    ) -> ProductOffer:
        """Создает торговое предложение с перехватом нарушений ограничений БД

        Args:
            user:           аутентифицированный пользователь-продавец
            product:        выбранная карточка товара
            price:          цена товара
            stock_quantity: количество товара на складе

        Returns:
            созданный объект ProductOffer

        Raises:
            ValueError: при дублировании товара у продавца или нарушении CHECK
        """
        seller = SellerOfferService.get_seller_for_user(user)
        if ProductOffer.objects.filter(product=product, seller=seller).exists():
            raise ValueError(SellerMessages.DUPLICATE_OFFER)

        try:
            return ProductOffer.objects.create(
                product=product,
                seller=seller,
                price=price,
                stock_quantity=stock_quantity,
            )
        except (IntegrityError, DataError) as err:
            raise ValueError(SellerMessages.DB_CONSTRAINT_ERROR) from err


    @staticmethod
    @transaction.atomic
    def update_offer(
        user: AbstractBaseUser,
        offer_id: int,
        price: Decimal,
        stock_quantity: int,
    ) -> ProductOffer:
        """Обновляет цену и остаток собственного предложения продавца

        Args:
            user:           аутентифицированный пользователь-продавец
            offer_id:       идентификатор изменяемого предложения
            price:          новая цена
            stock_quantity: новый остаток

        Returns:
            обновленный объект ProductOffer

        Raises:
            ValueError: если предложение чужое или нарушены ограничения БД
        """
        offer                = SellerOfferService.get_own_offer(user, offer_id)
        offer.price          = price
        offer.stock_quantity = stock_quantity
        try:
            offer.save()
        except (IntegrityError, DataError) as err:
            raise ValueError(SellerMessages.DB_CONSTRAINT_ERROR) from err
        return offer

    @staticmethod
    @transaction.atomic
    def delete_offer(user: AbstractBaseUser, offer_id: int) -> None:
        """Удаляет предложение продавца с обработкой ограничения ON DELETE RESTRICT

        Args:
            user:     аутентифицированный пользователь-продавец
            offer_id: идентификатор удаляемого предложения

        Raises:
            ValueError: если предложение чужое или уже участвует в заказах
        """
        offer = SellerOfferService.get_own_offer(user, offer_id)
        try:
            offer.delete()
        except (IntegrityError, DataError) as err:
            raise ValueError(SellerMessages.OFFER_DELETE_RESTRICTED) from err

    @staticmethod
    @transaction.atomic
    def create_product_and_offer(
        user: AbstractBaseUser,
        category: Category,
        name: str,
        description: str,
        price: Decimal,
        stock_quantity: int,
    ) -> ProductOffer:
        """Атомарно создает новую карточку товара и предложение текущего продавца

        Args:
            user:           аутентифицированный пользователь-продавец
            category:       выбранная категория каталога
            name:           название нового товара
            description:    текстовое описание товара
            price:          цена предложения
            stock_quantity: начальный остаток на складе

        Returns:
            созданный объект ProductOffer

        Raises:
            ValueError: при нарушении бизнес-правил или ограничений целостности БД
        """
        seller = SellerOfferService.get_seller_for_user(user)
        try:
            product = Product.objects.create(
                category=category,
                name=name.strip(),
                description=description.strip(),
            )
            return ProductOffer.objects.create(
                product=product,
                seller=seller,
                price=price,
                stock_quantity=stock_quantity,
            )
        except (IntegrityError, DataError) as err:
            raise ValueError(SellerMessages.DB_CONSTRAINT_ERROR) from err
