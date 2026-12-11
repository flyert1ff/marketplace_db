"""Содержит сервисный слой транзакционного оформления и чтения заказов"""

from django.contrib.auth.models import AbstractBaseUser
from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone

from shop.constants.catalog import CatalogLookups
from shop.constants.choices import OrderStatusChoices
from shop.constants.order import (
    OrderFields,
    OrderLookups,
    OrderMath,
    OrderMessages,
)
from shop.models import Customer, OrderInfo, OrderItem, ProductOffer, Promocode


class OrderService:
    """Инкапсулирует транзакционную логику создания заказов и выборки истории"""

    @staticmethod
    @transaction.atomic
    def place_order(
        user: AbstractBaseUser,
        offer_id: int,
        quantity: int,
        promo_code: str = '',
    ) -> OrderInfo:
        """Оформляет заказ в рамках одной транзакции с блокировкой остатков

        Args:
            user:       аутентифицированный пользователь-покупатель
            offer_id:   идентификатор выбранного торгового предложения
            quantity:   количество заказываемого товара
            promo_code: необязательный код скидочного промокода

        Returns:
            созданный объект OrderInfo с рассчитанной итоговой суммой

        Raises:
            ValueError: при нарушении бизнес-правил или нехватке товара
        """
        customer = Customer.objects.filter(user=user).first()
        if customer is None:
            raise ValueError(OrderMessages.CUSTOMER_REQUIRED)

        if quantity < OrderMath.MIN_QUANTITY:
            raise ValueError(OrderMessages.INVALID_QUANTITY)

        offer = (
            ProductOffer.objects
            .select_for_update()
            .select_related(CatalogLookups.PRODUCT)
            .filter(pk=offer_id)
            .first()
        )
        if offer is None:
            raise ValueError(OrderMessages.OFFER_NOT_FOUND)

        if offer.stock_quantity < quantity:
            raise ValueError(OrderMessages.INSUFFICIENT_STOCK.format(available=offer.stock_quantity))

        promo    = OrderService._apply_promocode(promo_code)
        subtotal = offer.price * quantity
        if promo is not None:
            multiplier = (OrderMath.PERCENT_BASE - promo.discount_percent) / OrderMath.PERCENT_BASE
            subtotal   = (subtotal * multiplier).quantize(OrderMath.DECIMAL_QUANT)

        order = OrderInfo.objects.create(
            customer=customer,
            promocode=promo,
            total_amount=subtotal,
            status=OrderStatusChoices.CREATED,
        )
        OrderItem.objects.create(
            order=order,
            offer=offer,
            quantity=quantity,
            price_at_purchase=offer.price,
        )

        offer.stock_quantity -= quantity
        offer.save(update_fields=[OrderFields.STOCK_QUANTITY])
        return order

    @staticmethod
    def _apply_promocode(promo_code: str) -> Promocode | None:
        """Проверяет промокод и атомарно увеличивает счетчик его использований

        Args:
            promo_code: строка кода промокода

        Returns:
            объект Promocode или None, если промокод не передан

        Raises:
            ValueError: если промокод не существует или истек срок его действия
        """
        if not promo_code:
            return None

        promo = (
            Promocode.objects
            .select_for_update()
            .filter(**{OrderLookups.CODE_IEXACT: promo_code})
            .first()
        )
        if promo is None:
            raise ValueError(OrderMessages.PROMO_NOT_FOUND)

        if promo.valid_until < timezone.now():
            raise ValueError(OrderMessages.PROMO_EXPIRED)

        promo.used_count += OrderMath.ONE_INCREMENT
        promo.save(update_fields=[OrderFields.USED_COUNT])
        return promo

    @staticmethod
    def get_customer_orders(user: AbstractBaseUser) -> QuerySet[OrderInfo]:
        """Возвращает историю заказов покупателя без проблемы N+1

        Args:
            user: аутентифицированный пользователь-покупатель


        Returns:
            набор заказов со связанными позициями, товарами, продавцами и промокодами
        """
        customer = Customer.objects.filter(user=user).first()
        if customer is None:
            return OrderInfo.objects.none()

        return (
            OrderInfo.objects
            .filter(customer=customer)
            .select_related(OrderLookups.PROMOCODE)
            .prefetch_related(
                OrderLookups.ITEMS_OFFER_PRODUCT,
                OrderLookups.ITEMS_OFFER_SELLER,
            )
            .order_by(OrderLookups.ORDER_DATE_DESC)
        )