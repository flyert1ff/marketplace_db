"""Содержит доменную модель отзывов покупателей о товарах"""

from django.db import models
from django.db.models import Q

from shop.constants.domain import DefaultValues, DomainBounds
from shop.constants.labels import DisplayTemplates, PluralNames, VerboseNames
from shop.constants.schema import (
    ConstraintNames,
    FieldNames,
    IndexNames,
    RelatedNames,
    TableNames,
)
from shop.models.catalog import Product
from shop.models.customer import Customer


class Review(models.Model):
    """Представляет отзыв покупателя с оценкой конкретного товара

    Attributes:
        customer:   ссылка на автора отзыва
        product:    ссылка на оцениваемый товар
        rating:     целочисленная оценка товара
        comment:    текстовый комментарий покупателя
        created_at: дата и время публикации отзыва
    """

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name=RelatedNames.REVIEWS,
        verbose_name=VerboseNames.CUSTOMER,
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name=RelatedNames.REVIEWS,
        verbose_name=VerboseNames.PRODUCT,
    )
    rating = models.IntegerField(
        verbose_name=VerboseNames.SCORE,
    )
    comment = models.TextField(
        blank=True,
        default=DefaultValues.EMPTY_STRING,
        verbose_name=VerboseNames.COMMENT,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=VerboseNames.CREATED_AT,
    )

    class Meta:
        """Определяет параметры таблицы, ограничения и индексы отзывов"""

        db_table            = TableNames.REVIEW
        verbose_name        = VerboseNames.REVIEW
        verbose_name_plural = PluralNames.REVIEWS
        constraints         = [
            models.CheckConstraint(
                condition=(
                    Q(rating__gte=DomainBounds.REVIEW_RATING_MIN)
                    & Q(rating__lte=DomainBounds.REVIEW_RATING_MAX)
                ),
                name=ConstraintNames.CHK_REVIEW_RATING,
            ),
            models.UniqueConstraint(
                fields=[FieldNames.CUSTOMER, FieldNames.PRODUCT],
                name=ConstraintNames.UQ_REVIEW_CUSTOMER_PRODUCT,
            ),
        ]
        indexes = [
            models.Index(
                fields=[FieldNames.PRODUCT, FieldNames.RATING],
                name=IndexNames.REVIEW_PRODUCT_RATING,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает краткую сводку по отзыву покупателя

        Returns:
            строка с названием товара и выставленной оценкой
        """
        return DisplayTemplates.REVIEW.format(
            product_name=self.product.name,
            rating=self.rating,
            max_rating=DomainBounds.REVIEW_RATING_MAX,
        )
