"""Содержит доменные модели продавцов, их реквизитов и торговых предложений"""

from django.db import models
from django.db.models import Q
from django.conf import settings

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
    RelatedNames,
    TableNames,
)
from shop.models.catalog import Product


class Seller(models.Model):
    """Представляет продавца (магазин) на платформе маркетплейса

    Attributes:
        name:          уникальное наименование магазина
        contact_email: уникальный контактный email продавца
        rating:        денормализованный агрегированный рейтинг продавца
        user:          необязательная ссылка на учетную запись входа
    """

    name = models.CharField(
        max_length=FieldLengths.NAME_MEDIUM,
        unique=True,
        verbose_name=VerboseNames.SHOP_NAME,
    )
    contact_email = models.EmailField(
        unique=True,
        verbose_name=VerboseNames.CONTACT_EMAIL,
    )
    rating = models.DecimalField(
        max_digits=DecimalConfig.RATING_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        default=DefaultValues.DECIMAL_ZERO,
        verbose_name=VerboseNames.RATING,
    )
    user = models.OneToOneField(
            settings.AUTH_USER_MODEL,
            on_delete=models.SET_NULL,
            null=True,
            blank=True,
            related_name=RelatedNames.SELLER_ACCOUNT,
            verbose_name=VerboseNames.USER_ACCOUNT
        )

    class Meta:
        """Определяет параметры таблицы и ограничения продавцов"""

        db_table            = TableNames.SELLER
        verbose_name        = VerboseNames.SELLER
        verbose_name_plural = PluralNames.SELLERS
        constraints         = [
            models.CheckConstraint(
                condition=(
                    Q(rating__gte=DomainBounds.SELLER_RATING_MIN)
                    & Q(rating__lte=DomainBounds.SELLER_RATING_MAX)
                ),
                name=ConstraintNames.CHK_SELLER_RATING,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает наименование магазина продавца

        Returns:
            строка с названием продавца
        """
        return self.name


class SellerRequisites(models.Model):
    """Представляет юридические реквизиты продавца (связь 1:1)

    Attributes:
        seller:       ссылка на продавца, выступающая первичным ключом
        inn:          уникальный идентификационный номер налогоплательщика
        bank_account: номер расчетного счета продавца
    """

    seller = models.OneToOneField(
        Seller,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name=RelatedNames.REQUISITES,
        verbose_name=VerboseNames.SELLER,
    )
    inn = models.CharField(
        max_length=FieldLengths.INN,
        unique=True,
        verbose_name=VerboseNames.INN,
    )
    bank_account = models.CharField(
        max_length=FieldLengths.BANK_ACCOUNT,
        verbose_name=VerboseNames.BANK_ACCOUNT,
    )

    class Meta:
        """Определяет параметры таблицы реквизитов продавцов"""

        db_table            = TableNames.SELLER_REQUISITES
        verbose_name        = VerboseNames.SELLER_REQUISITES
        verbose_name_plural = PluralNames.SELLER_REQUISITES

    def __str__(self) -> str:
        """Возвращает строковое представление реквизитов продавца

        Returns:
            строка с названием магазина и его ИНН
        """
        return DisplayTemplates.SELLER_REQUISITES.format(
            seller_name=self.seller.name,
            inn=self.inn,
        )


class ProductOffer(models.Model):
    """Представляет торговое предложение продавца на конкретный товар

    Attributes:
        product:        ссылка на карточку товара в каталоге
        seller:         ссылка на продавца-владельца предложения
        price:          текущая цена товара у данного продавца
        stock_quantity: доступное количество товара на складе
    """


    product = models.ForeignKey(
        Product,
        on_delete=models.RESTRICT,
        related_name=RelatedNames.OFFERS,
        verbose_name=VerboseNames.PRODUCT,
    )
    seller = models.ForeignKey(
        Seller,
        on_delete=models.CASCADE,
        related_name=RelatedNames.OFFERS,
        verbose_name=VerboseNames.SELLER,
    )
    price = models.DecimalField(
        max_digits=DecimalConfig.PRICE_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        verbose_name=VerboseNames.PRICE,
    )
    stock_quantity = models.IntegerField(
        default=DefaultValues.ZERO_INT,
        verbose_name=VerboseNames.STOCK_QUANTITY,
    )

    class Meta:
        """Определяет параметры таблицы, ограничения и индексы предложений"""

        db_table            = TableNames.PRODUCT_OFFER
        verbose_name        = VerboseNames.PRODUCT_OFFER
        verbose_name_plural = PluralNames.PRODUCT_OFFERS
        constraints         = [
            models.CheckConstraint(
                condition=Q(price__gt=DomainBounds.PRICE_MIN_EXCLUSIVE),
                name=ConstraintNames.CHK_OFFER_PRICE,
            ),
            models.CheckConstraint(
                condition=Q(stock_quantity__gte=DomainBounds.STOCK_MIN),
                name=ConstraintNames.CHK_OFFER_STOCK,
            ),
            models.UniqueConstraint(
                fields=[FieldNames.PRODUCT, FieldNames.SELLER],
                name=ConstraintNames.UQ_OFFER_PRODUCT_SELLER,
            ),
        ]
        indexes = [
            models.Index(
                fields=[FieldNames.PRICE],
                name=IndexNames.OFFER_PRICE,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает сводку по торговому предложению

        Returns:
            строка с названием товара, продавцом и ценой
        """
        return DisplayTemplates.PRODUCT_OFFER.format(
            product_name=self.product.name,
            seller_name=self.seller.name,
            price=self.price,
        )