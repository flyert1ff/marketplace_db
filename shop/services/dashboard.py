"""Содержит сервисный слой расчета сводных KPI для главной страницы"""

from typing import Any

from django.contrib.auth.models import AbstractBaseUser, User
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import Coalesce

from shop.constants.auth import RoleNames
from shop.constants.backup import BackupStatusChoices
from shop.constants.choices import OrderStatusChoices
from shop.constants.dashboard import DashboardFields, DashboardKeys
from shop.constants.domain import DefaultValues
from shop.models import (
    BackupLog,
    Customer,
    OrderInfo,
    OrderItem,
    Product,
    ProductOffer,
    Review,
    Seller,
)
from shop.services.auth import AuthService


class DashboardService:
    """Инкапсулирует формирование агрегированной статистики в зависимости от роли"""

    @staticmethod
    def get_stats_for_user(user: AbstractBaseUser) -> dict[str, Any]:
        """Возвращает набор сводных показателей для роли текущего пользователя

        Args:
            user: аутентифицированный пользователь

        Returns:
            словарь со статистическими показателями для отображения на главной
        """
        role = AuthService.get_user_role(user)
        if role == RoleNames.ADMIN:
            return DashboardService._build_admin_stats()
        if role == RoleNames.SELLER:
            return DashboardService._build_seller_stats(user)
        if role == RoleNames.CUSTOMER:
            return DashboardService._build_customer_stats(user)
        return {}

    @staticmethod
    def _build_admin_stats() -> dict[str, Any]:
        """Собирает общую статистику платформы для администратора

        Returns:
            словарь с общим числом товаров, заказов, выручкой, юзерами и статусом бэкапа
        """
        revenue_agg = (
            OrderInfo.objects
            .exclude(status=OrderStatusChoices.CANCELLED)
            .aggregate(
                total=Coalesce(
                    Sum(DashboardFields.TOTAL_AMOUNT),
                    DefaultValues.DECIMAL_ZERO,
                )
            )
        )
        latest_backup = BackupLog.objects.order_by(DashboardFields.CREATED_AT_DESC).first()
        backup_ok     = (
            latest_backup.status == BackupStatusChoices.SUCCESS
            if latest_backup is not None
            else None
        )

        return {
            DashboardKeys.PRODUCTS_COUNT: Product.objects.count(),
            DashboardKeys.ORDERS_COUNT:   OrderInfo.objects.count(),
            DashboardKeys.TOTAL_REVENUE:  revenue_agg['total'],
            DashboardKeys.ACTIVE_USERS:   User.objects.filter(is_active=True).count(),
            DashboardKeys.BACKUP_OK:      backup_ok,
        }

    @staticmethod
    def _build_seller_stats(user: AbstractBaseUser) -> dict[str, Any]:
        """Собирает статистику продаж и склада для магазина продавца

        Args:
            user: пользователь с ролью продавца

        Returns:
            словарь с числом предложений, остатками, продажами и рейтингом магазина
        """
        seller = Seller.objects.filter(user=user).first()
        if seller is None:
            return {
                DashboardKeys.OFFERS_COUNT:   DefaultValues.ZERO_INT,
                DashboardKeys.TOTAL_STOCK:    DefaultValues.ZERO_INT,
                DashboardKeys.SOLD_ITEMS:     DefaultValues.ZERO_INT,
                DashboardKeys.SELLER_REVENUE: DefaultValues.DECIMAL_ZERO,
                DashboardKeys.SELLER_RATING:  DefaultValues.DECIMAL_ZERO,
            }


        offers_agg = ProductOffer.objects.filter(seller=seller).aggregate(
            cnt=Count(DashboardFields.ID),
            stock=Coalesce(Sum(DashboardFields.STOCK_QUANTITY), DefaultValues.ZERO_INT),
        )
        line_total_expr = ExpressionWrapper(
            F(DashboardFields.QUANTITY) * F(DashboardFields.PRICE_AT_PURCHASE),
            output_field=DecimalField(
                max_digits=DashboardFields.DECIMAL_DIGITS,
                decimal_places=DashboardFields.DECIMAL_PLACES,
            ),
        )
        sales_agg = (
            OrderItem.objects
            .filter(**{DashboardFields.OFFER_SELLER: seller})
            .exclude(**{DashboardFields.ORDER_STATUS: OrderStatusChoices.CANCELLED})
            .aggregate(
                sold_qty=Coalesce(Sum(DashboardFields.QUANTITY), DefaultValues.ZERO_INT),
                revenue=Coalesce(Sum(line_total_expr), DefaultValues.DECIMAL_ZERO),
            )
        )

        return {
            DashboardKeys.OFFERS_COUNT:   offers_agg['cnt'],
            DashboardKeys.TOTAL_STOCK:    offers_agg['stock'],
            DashboardKeys.SOLD_ITEMS:     sales_agg['sold_qty'],
            DashboardKeys.SELLER_REVENUE: sales_agg['revenue'],
            DashboardKeys.SELLER_RATING:  seller.rating,
        }

    @staticmethod
    def _build_customer_stats(user: AbstractBaseUser) -> dict[str, Any]:
        """Собирает статистику покупок и отзывов для личного кабинета покупателя

        Args:
            user: пользователь с ролью покупателя

        Returns:
            словарь с количеством заказов, суммой покупок и количеством отзывов
        """
        customer = Customer.objects.filter(user=user).first()
        if customer is None:
            return {
                DashboardKeys.MY_ORDERS_COUNT:  DefaultValues.ZERO_INT,
                DashboardKeys.MY_SPENT:         DefaultValues.DECIMAL_ZERO,
                DashboardKeys.MY_REVIEWS_COUNT: DefaultValues.ZERO_INT,
            }

        orders_agg = OrderInfo.objects.filter(customer=customer).aggregate(
            cnt=Count(DashboardFields.ID),
            spent=Coalesce(Sum(DashboardFields.TOTAL_AMOUNT), DefaultValues.DECIMAL_ZERO),
        )

        return {
            DashboardKeys.MY_ORDERS_COUNT:  orders_agg['cnt'],
            DashboardKeys.MY_SPENT:         orders_agg['spent'],
            DashboardKeys.MY_REVIEWS_COUNT: Review.objects.filter(customer=customer).count(),
        }