"""Содержит доменные модели промокодов, заказов и позиций заказов"""

from django.db import models
from django.db.models import Q

from shop.constants.choices import OrderStatusChoices
from shop.constants.domain import (
    DecimalConfig,
    DefaultValues,
    DomainBounds,
    FieldLengths,
)
from shop.constants.labels import DisplayTemplates, PluralNames, VerboseNames
from shop.constants.schema import (
    ConstraintNames,
    FieldNames,
    IndexNames,
    ModelRefs,
    RelatedNames,
    TableNames,
)
from shop.models.customer import Customer
from shop.models.seller import ProductOffer


class Promocode(models.Model):
    """Представляет промокод на процентную скидку при оформлении заказа

    Attributes:
        code:             уникальный символьный код промокода
        discount_percent: размер скидки в процентах
        valid_until:      дата и время окончания действия промокода
    """

    code = models.CharField(
        max_length=FieldLengths.PROMOCODE,
        unique=True,
        verbose_name=VerboseNames.PROMOCODE_CODE,
    )
    discount_percent = models.IntegerField(
        verbose_name=VerboseNames.DISCOUNT_PERCENT,
    )
    valid_until = models.DateTimeField(
        verbose_name=VerboseNames.VALID_UNTIL,
    )
    used_count = models.IntegerField(
        default=DefaultValues.ZERO_INT,
        verbose_name=VerboseNames.USED_COUNT,
    )

    class Meta:
        """Определяет параметры таблицы и ограничения промокодов"""

        db_table            = TableNames.PROMOCODE
        verbose_name        = VerboseNames.PROMOCODE
        verbose_name_plural = PluralNames.PROMOCODES
        constraints         = [
            models.CheckConstraint(
                condition=(
                    Q(discount_percent__gte=DomainBounds.DISCOUNT_MIN)
                    & Q(discount_percent__lte=DomainBounds.DISCOUNT_MAX)
                ),
                name=ConstraintNames.CHK_PROMOCODE_DISCOUNT,
            ),
            models.CheckConstraint(
                condition=Q(used_count__gte=DomainBounds.USED_COUNT_MIN),
                name=ConstraintNames.CHK_PROMOCODE_USED_COUNT,
            )
        ]

    def __str__(self) -> str:
        """Возвращает строковое представление промокода

        Returns:
            код промокода и размер его скидки
        """
        return DisplayTemplates.PROMOCODE.format(
            code=self.code,
            discount=self.discount_percent,
        )


class OrderInfo(models.Model):
    """Представляет заказ, оформленный покупателем

    Attributes:
        customer:     ссылка на покупателя, оформившего заказ
        promocode:    опциональная ссылка на примененный промокод
        order_date:   дата и время создания заказа
        total_amount: денормализованная итоговая сумма заказа с учетом скидки
        status:       текущий статус жизненного цикла заказа
        offers:       связь M:M с торговыми предложениями через OrderItem
    """

    customer = models.ForeignKey(
        Customer,
        on_delete=models.RESTRICT,
        related_name=RelatedNames.ORDERS,
        verbose_name=VerboseNames.CUSTOMER,
    )
    promocode = models.ForeignKey(
        Promocode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name=RelatedNames.ORDERS,
        verbose_name=VerboseNames.PROMOCODE,
    )
    order_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name=VerboseNames.ORDER_DATE,
    )
    total_amount = models.DecimalField(
        max_digits=DecimalConfig.TOTAL_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        default=DefaultValues.DECIMAL_ZERO,
        verbose_name=VerboseNames.TOTAL_AMOUNT,
    )
    status = models.CharField(
        max_length=FieldLengths.STATUS,
        choices=OrderStatusChoices.choices,
        default=OrderStatusChoices.CREATED,
        verbose_name=VerboseNames.STATUS,
    )
    offers = models.ManyToManyField(
        ProductOffer,
        through=ModelRefs.ORDER_ITEM,
        related_name=RelatedNames.ORDERS,
        verbose_name=VerboseNames.OFFERS,
    )

    class Meta:
        """Определяет параметры таблицы, ограничения и индексы заказов"""


        db_table            = TableNames.ORDER_INFO
        verbose_name        = VerboseNames.ORDER_INFO
        verbose_name_plural = PluralNames.ORDER_INFOS
        constraints         = [
            models.CheckConstraint(
                condition=Q(total_amount__gte=DomainBounds.TOTAL_AMOUNT_MIN),
                name=ConstraintNames.CHK_ORDER_TOTAL,
            ),
            models.CheckConstraint(
                condition=Q(status__in=OrderStatusChoices.values),
                name=ConstraintNames.CHK_ORDER_STATUS,
            ),
        ]
        indexes = [
            models.Index(
                fields=[FieldNames.ORDER_DATE],
                name=IndexNames.ORDER_DATE,
            ),
            models.Index(
                fields=[FieldNames.STATUS, FieldNames.ORDER_DATE],
                name=IndexNames.ORDER_STATUS_DATE,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает номер и локализованный статус заказа

        Returns:
            строка с идентификатором и статусом заказа
        """
        return DisplayTemplates.ORDER_INFO.format(
            pk=self.pk,
            status=self.get_status_display(),
        )


class OrderItem(models.Model):
    """Представляет позицию в заказе (атрибутивная связь M:M)

    Attributes:
        order:             ссылка на родительский заказ
        offer:             ссылка на выбранное торговое предложение
        quantity:          количество единиц товара в позиции
        price_at_purchase: зафиксированная цена за единицу на момент покупки
    """

    order = models.ForeignKey(
        OrderInfo,
        on_delete=models.CASCADE,
        related_name=RelatedNames.ORDER_ITEMS,
        verbose_name=VerboseNames.ORDER,
    )
    offer = models.ForeignKey(
        ProductOffer,
        on_delete=models.RESTRICT,
        related_name=RelatedNames.ORDER_ITEMS,
        verbose_name=VerboseNames.OFFER,
    )
    quantity = models.IntegerField(
        verbose_name=VerboseNames.QUANTITY,
    )
    price_at_purchase = models.DecimalField(
        max_digits=DecimalConfig.PRICE_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        verbose_name=VerboseNames.PRICE_AT_PURCHASE,
    )

    class Meta:
        """Определяет параметры таблицы и ограничения позиций заказа"""

        db_table            = TableNames.ORDER_ITEM
        verbose_name        = VerboseNames.ORDER_ITEM
        verbose_name_plural = PluralNames.ORDER_ITEMS
        constraints         = [
            models.CheckConstraint(
                condition=Q(quantity__gt=DomainBounds.QUANTITY_MIN_EXCLUSIVE),
                name=ConstraintNames.CHK_ITEM_QUANTITY,
            ),
            models.CheckConstraint(
                condition=Q(price_at_purchase__gt=DomainBounds.PRICE_MIN_EXCLUSIVE),
                name=ConstraintNames.CHK_ITEM_PRICE,
            ),
            models.UniqueConstraint(
                fields=[FieldNames.ORDER, FieldNames.OFFER],
                name=ConstraintNames.UQ_ORDER_ITEM,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает строковое представление позиции заказа

        Returns:
            строка с номером заказа, названием товара и количеством
        """
        return DisplayTemplates.ORDER_ITEM.format(
            order_id=self.order_id,
            product_name=self.offer.product.name,
            quantity=self.quantity,
        )