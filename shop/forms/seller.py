"""Содержит формы создания и редактирования торговых предложений продавца"""

from django import forms

from shop.constants.seller import SellerFormFields, SellerLimits, SellerLookups
from shop.models import Product, ProductOffer


class OfferCreateForm(forms.ModelForm):
    """Описывает форму создания нового торгового предложения"""

    product        = forms.ModelChoiceField(queryset=Product.objects.order_by(SellerLookups.ORDER_NAME))
    price          = forms.DecimalField(min_value=SellerLimits.MIN_PRICE)
    stock_quantity = forms.IntegerField(min_value=SellerLimits.MIN_STOCK)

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

    price          = forms.DecimalField(min_value=SellerLimits.MIN_PRICE)
    stock_quantity = forms.IntegerField(min_value=SellerLimits.MIN_STOCK)

    class Meta:
        """Определяет связанную модель и поля обновления предложения"""

        model  = ProductOffer
        fields = [
            SellerFormFields.PRICE,
            SellerFormFields.STOCK_QUANTITY,
        ]