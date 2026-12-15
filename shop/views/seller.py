"""Содержит представления кабинета продавца для CRUD торговых предложений"""

from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from shop.constants.auth import RoleNames
from shop.constants.domain import DefaultValues
from shop.constants.seller import (
    SellerLabels,
    SellerLimits,
    SellerMessages,
    SellerParams,
    SellerFormFields
)
from shop.constants.web import ContextKeys, RouteNames, TemplatePaths
from shop.decorators import role_required
from shop.forms.seller import OfferCreateForm, OfferUpdateForm, NewProductOfferForm
from shop.services.seller import SellerOfferService
from shop.constants.catalog_mgmt import CatalogMgmtLabels, CatalogMgmtMessages,  SellerNewProductFields



@role_required(RoleNames.SELLER)
def seller_offers_view(request: HttpRequest) -> HttpResponse:
    """Отображает список предложений текущего продавца с поиском и пагинацией

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница списка предложений магазина
    """
    search_query = request.GET.get(SellerParams.SEARCH, DefaultValues.EMPTY_STRING).strip()
    page_number  = request.GET.get(SellerParams.PAGE)

    try:
        offers = SellerOfferService.get_seller_offers(request.user, search_query)
    except ValueError as err:
        messages.error(request, str(err))
        return redirect(RouteNames.HOME)

    paginator = Paginator(offers, SellerLimits.PAGE_SIZE)
    context   = {
        ContextKeys.PAGE_OBJ:     paginator.get_page(page_number),
        ContextKeys.SEARCH_QUERY: search_query,
    }
    return render(request, TemplatePaths.SELLER_OFFERS, context)


@role_required(RoleNames.SELLER)
def offer_create_view(request: HttpRequest) -> HttpResponse:
    """Обрабатывает создание нового торгового предложения продавца

    Args:
        request: входящий HTTP-запрос

    Returns:
        страница формы создания или редирект на список предложений
    """
    form = OfferCreateForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            SellerOfferService.create_offer(
                user=request.user,
                product=form.cleaned_data[SellerFormFields.PRODUCT],
                price=form.cleaned_data[SellerFormFields.PRICE],
                stock_quantity=form.cleaned_data[SellerFormFields.STOCK_QUANTITY],
            )
            messages.success(request, SellerMessages.OFFER_CREATED)
            return redirect(RouteNames.SELLER_OFFERS)
        except ValueError as err:
            messages.error(request, str(err))

    context = {
        ContextKeys.FORM:       form,
        ContextKeys.PAGE_TITLE: SellerLabels.TITLE_CREATE,
    }
    return render(request, TemplatePaths.OFFER_FORM, context)


@role_required(RoleNames.SELLER)
def offer_edit_view(request: HttpRequest, offer_id: int) -> HttpResponse:
    """Обрабатывает редактирование собственного предложения продавца

    Args:
        request:  входящий HTTP-запрос
        offer_id: идентификатор изменяемого предложения

    Returns:
        страница формы редактирования или редирект на список предложений
    """
    try:
        offer = SellerOfferService.get_own_offer(request.user, offer_id)
    except ValueError as err:
        messages.error(request, str(err))
        return redirect(RouteNames.SELLER_OFFERS)

    form = OfferUpdateForm(request.POST or None, instance=offer)
    if request.method == 'POST' and form.is_valid():
        try:
            SellerOfferService.update_offer(
                user=request.user,
                offer_id=offer.pk,
                price=form.cleaned_data['price'],
                stock_quantity=form.cleaned_data['stock_quantity'],
            )
            messages.success(request, SellerMessages.OFFER_UPDATED)
            return redirect(RouteNames.SELLER_OFFERS)
        except ValueError as err:
            messages.error(request, str(err))


    context = {
        ContextKeys.FORM:       form,
        ContextKeys.OFFER:      offer,
        ContextKeys.PAGE_TITLE: SellerLabels.TITLE_EDIT,
    }
    return render(request, TemplatePaths.OFFER_FORM, context)


@require_POST
@role_required(RoleNames.SELLER)
def offer_delete_view(request: HttpRequest, offer_id: int) -> HttpResponse:
    """Обрабатывает удаление предложения продавца с защитой от связанных заказов

    Args:
        request:  входящий HTTP-запрос (POST)
        offer_id: идентификатор удаляемого предложения

    Returns:
        редирект обратно на список предложений магазина
    """
    try:
        SellerOfferService.delete_offer(request.user, offer_id)
        messages.success(request, SellerMessages.OFFER_DELETED)
    except ValueError as err:
        messages.error(request, str(err))

    return redirect(RouteNames.SELLER_OFFERS)

@role_required(RoleNames.SELLER)
def offer_create_with_product_view(request: HttpRequest) -> HttpResponse:
    """Обрабатывает одновременное создание нового товара и предложения продавца

    Args:
        request: входящий HTTP-запрос

    Returns:
        страница формы или редирект на список предложений
    """
    form = NewProductOfferForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            SellerOfferService.create_product_and_offer(
                user=request.user,
                category=form.cleaned_data[SellerNewProductFields.CATEGORY],
                name=form.cleaned_data[SellerNewProductFields.NAME],
                description=form.cleaned_data[SellerNewProductFields.DESCRIPTION],
                price=form.cleaned_data[SellerNewProductFields.PRICE],
                stock_quantity=form.cleaned_data[SellerNewProductFields.STOCK_QUANTITY],
            )
            messages.success(request, CatalogMgmtMessages.NEW_PRODUCT_OFFER_DONE)
            return redirect(RouteNames.SELLER_OFFERS)
        except ValueError as err:
            messages.error(request, str(err))

    context = {
        ContextKeys.FORM:       form,
        ContextKeys.PAGE_TITLE: CatalogMgmtLabels.TITLE_NEW_PRODUCT_OFFER,
    }
    return render(request, TemplatePaths.OFFER_FORM, context)