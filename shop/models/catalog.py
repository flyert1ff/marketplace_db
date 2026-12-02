"""Содержит доменные модели каталога товаров и категорий"""

from django.db import models

from shop.constants.domain import DefaultValues, FieldLengths
from shop.constants.labels import PluralNames, VerboseNames
from shop.constants.schema import (
    FieldNames,
    IndexNames,
    ModelRefs,
    RelatedNames,
    TableNames,
)


class Category(models.Model):
    """Представляет категорию товаров в иерархическом каталоге

    Attributes:
        parent: cсылка на родительскую категорию для построения дерева
        name: уникальное наименование категории
    """

    parent = models.ForeignKey(
        ModelRefs.SELF,
        on_delete=models.RESTRICT,
        null=True,
        blank=True,
        related_name=RelatedNames.SUBCATEGORIES,
        verbose_name=VerboseNames.PARENT_CATEGORY,
    )
    name = models.CharField(
        max_length=FieldLengths.NAME_MEDIUM,
        unique=True,
        verbose_name=VerboseNames.NAME,
    )

    class Meta:
        """Определяет параметры таблицы категорий в базе данных"""

        db_table = TableNames.CATEGORY
        verbose_name = VerboseNames.CATEGORY
        verbose_name_plural = PluralNames.CATEGORIES

    def __str__(self) -> str:
        """Возвращает строковое представление объекта категории

        Returns:
            Наименование категории
        """
        return self.name


class Product(models.Model):
    """Представляет базовую карточку товара в каталоге маркетплейса

    Attributes:
        category: ссылка на категорию, к которой относится товар
        name: наименование товара
        description: подробное текстовое описание товара
    """

    category = models.ForeignKey(
        Category,
        on_delete=models.RESTRICT,
        related_name=RelatedNames.PRODUCTS,
        verbose_name=VerboseNames.CATEGORY,
    )
    name = models.CharField(
        max_length=FieldLengths.NAME_LONG,
        verbose_name=VerboseNames.PRODUCT_NAME,
    )
    description = models.TextField(
        blank=True,
        default=DefaultValues.EMPTY_STRING,
        verbose_name=VerboseNames.DESCRIPTION,
    )

    class Meta:
        """Определяет параметры таблицы и индексы товаров"""

        db_table = TableNames.PRODUCT
        verbose_name = VerboseNames.PRODUCT
        verbose_name_plural = PluralNames.PRODUCTS
        indexes = [
            models.Index(
                fields=[FieldNames.NAME],
                name=IndexNames.PRODUCT_NAME,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает строковое представление товара

        Returns:
            Наименование товара
        """
        return self.name
