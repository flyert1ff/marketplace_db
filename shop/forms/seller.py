"""Содержит формы создания и редактирования торговых предложений продавца"""

from django import forms

from shop.constants.seller import SellerFormFields, SellerLimits, SellerLookups
from shop.constants.catalog_mgmt import CatalogMgmtFormats, CatalogMgmtLabels
from shop.constants.domain import FieldLengths, DecimalConfig, DomainBounds
from shop.constants.labels import VerboseNames
from shop.models import Product, ProductOffer
from shop.models import Category

class OfferCreateForm(forms.ModelForm):
    """Описывает форму создания нового торгового предложения"""

    product        = forms.ModelChoiceField(
        queryset=Product.objects.order_by(SellerLookups.ORDER_NAME),
        label=VerboseNames.PRODUCT,
        empty_label=CatalogMgmtLabels.EMPTY_CHOICE_OPTION,
    )
    price = forms.DecimalField(
        min_value=SellerLimits.MIN_PRICE,
        max_value=DomainBounds.MAX_PRICE,
        max_digits=DecimalConfig.PRICE_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        label=VerboseNames.PRICE,
    )
    stock_quantity = forms.IntegerField(
        min_value=SellerLimits.MIN_STOCK,
        max_value=DomainBounds.MAX_STOCK,
        label=VerboseNames.STOCK_QUANTITY,
    )



    class Meta:
        """Определяет связанную модель и редактируемые поля формы"""

        model  = ProductOffer
        fields = [
            SellerFormFields.PRODUCT,
            SellerFormFields.PRICE,
            SellerFormFields.STOCK_QUANTITY,
        ]


class OfferUpdateForm(forms.ModelForm):
    """Описывает форму редактирования цены и остатка существующего предложения"""

    price = forms.DecimalField(
        min_value=SellerLimits.MIN_PRICE,
        max_value=DomainBounds.MAX_PRICE,
        max_digits=DecimalConfig.PRICE_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        label=VerboseNames.PRICE,
    )
    stock_quantity = forms.IntegerField(
        min_value=SellerLimits.MIN_STOCK,
        max_value=DomainBounds.MAX_STOCK,
        label=VerboseNames.STOCK_QUANTITY,
    )


    class Meta:
        """Определяет связанную модель и поля обновления предложения"""

        model  = ProductOffer
        fields = [
            SellerFormFields.PRICE,
            SellerFormFields.STOCK_QUANTITY,
        ]

class NewProductOfferForm(forms.Form):
    """Описывает форму одновременного создания нового товара и предложения продавца"""

    category = forms.ModelChoiceField(
        queryset=Category.objects.order_by(SellerLookups.ORDER_NAME),
        label=CatalogMgmtLabels.LABEL_CATEGORY,
        empty_label=CatalogMgmtLabels.EMPTY_CHOICE_OPTION
    )
    name = forms.CharField(
        max_length=FieldLengths.NAME_LONG,
        label=CatalogMgmtLabels.LABEL_PRODUCT_NAME,
    )
    description = forms.CharField(
        required=False,
        label=CatalogMgmtLabels.LABEL_DESCRIPTION,
        widget=forms.Textarea(attrs={'rows': CatalogMgmtFormats.TEXTAREA_ROWS}),
    )
    price = forms.DecimalField(
        min_value=SellerLimits.MIN_PRICE,
        max_value=DomainBounds.MAX_PRICE,
        max_digits=DecimalConfig.PRICE_MAX_DIGITS,
        decimal_places=DecimalConfig.DECIMAL_PLACES,
        label=CatalogMgmtLabels.LABEL_PRICE,
    )
    stock_quantity = forms.IntegerField(
        min_value=SellerLimits.MIN_STOCK,
        max_value=DomainBounds.MAX_STOCK,
        label=CatalogMgmtLabels.LABEL_STOCK,
    )

