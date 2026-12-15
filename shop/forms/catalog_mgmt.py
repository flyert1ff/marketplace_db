"""Содержит формы управления промокодами, категориями и карточками товаров"""

from django import forms

from shop.constants.catalog_mgmt import (
    CatalogMgmtFormats,
    CatalogMgmtLabels,
    CatalogMgmtQueries,
    CategoryFormFields,
    ProductFormFields,
    PromoFormFields,
)
from shop.constants.domain import DomainBounds
from shop.constants.labels import VerboseNames
from shop.models import Category, Product, Promocode


class PromocodeForm(forms.ModelForm):
    """Описывает форму создания скидочного промокода администратором"""

    discount_percent = forms.IntegerField(
        min_value=DomainBounds.DISCOUNT_MIN,
        max_value=DomainBounds.DISCOUNT_MAX,
        label=VerboseNames.DISCOUNT_PERCENT,
    )
    valid_until = forms.DateTimeField(
        label=VerboseNames.VALID_UNTIL,
        input_formats=CatalogMgmtFormats.DATETIME_INPUT_FORMATS,
        widget=forms.DateTimeInput(attrs={'type': CatalogMgmtFormats.DATETIME_LOCAL_TYPE}),
    )

    class Meta:
        """Определяет связанную модель и поля формы промокода"""

        model  = Promocode
        fields = [
            PromoFormFields.CODE,
            PromoFormFields.DISCOUNT_PERCENT,
            PromoFormFields.VALID_UNTIL,
        ]


class CategoryForm(forms.ModelForm):
    """Описывает форму добавления новой категории в иерархический каталог"""

    parent = forms.ModelChoiceField(
        queryset=Category.objects.order_by(CatalogMgmtQueries.ORDER_NAME),
        required=False,
        label=VerboseNames.PARENT_CATEGORY,
        empty_label=CatalogMgmtLabels.NO_PARENT_CATEGORY,
    )

    class Meta:
        """Определяет связанную модель и поля формы категории"""

        model  = Category
        fields = [
            CategoryFormFields.NAME,
            CategoryFormFields.PARENT,
        ]


class ProductForm(forms.ModelForm):
    """Описывает форму создания базовой карточки товара"""

    category = forms.ModelChoiceField(
        queryset=Category.objects.order_by(CatalogMgmtQueries.ORDER_NAME),
        label=VerboseNames.CATEGORY,
        empty_label=CatalogMgmtLabels.EMPTY_CHOICE_OPTION,
    )

    class Meta:
        """Определяет связанную модель и поля формы товара"""

        model   = Product
        fields  = [
            ProductFormFields.CATEGORY,
            ProductFormFields.NAME,
            ProductFormFields.DESCRIPTION,
        ]
        widgets = {
            ProductFormFields.DESCRIPTION: forms.Textarea(
                attrs={'rows': CatalogMgmtFormats.TEXTAREA_ROWS}
            ),
        }
