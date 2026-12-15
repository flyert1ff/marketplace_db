"""Содержит представления управления промокодами, категориями и товарами для админа"""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from shop.constants.web import PaginationConfig, PaginationParams
from shop.constants.auth import RoleNames
from shop.constants.catalog_mgmt import (
    CatalogMgmtActions,
    CatalogMgmtMessages,
    CategoryFormFields,
    ProductFormFields,
    PromoFormFields,
)
from shop.constants.web import ContextKeys, RouteNames, TemplatePaths
from shop.decorators import role_required
from shop.forms.catalog_mgmt import CategoryForm, ProductForm, PromocodeForm
from shop.services.catalog_mgmt import CatalogAdminService


@role_required(RoleNames.ADMIN)
def promocode_list_view(request: HttpRequest) -> HttpResponse:
    """Отображает список промокодов и обрабатывает создание нового промокода

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница управления промокодами
    """
    form = PromocodeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            promo = CatalogAdminService.create_promocode(
                code=form.cleaned_data[PromoFormFields.CODE],
                discount_percent=form.cleaned_data[PromoFormFields.DISCOUNT_PERCENT],
                valid_until=form.cleaned_data[PromoFormFields.VALID_UNTIL],
            )
            messages.success(request, CatalogMgmtMessages.PROMO_CREATED.format(code=promo.code))
            return redirect(RouteNames.PROMOCODES)
        except ValueError as err:
            messages.error(request, str(err))

    promocodes_qs = CatalogAdminService.get_promocodes()
    page_obj      = Paginator(promocodes_qs, PaginationConfig.DEFAULT_PAGE_SIZE).get_page(
        request.GET.get(PaginationParams.PAGE)
    )
    context = {
        ContextKeys.PROMOCODES: page_obj,
        ContextKeys.PROMO_FORM: form,
    }

    return render(request, TemplatePaths.PROMOCODES, context)


@require_POST
@role_required(RoleNames.ADMIN)
def promocode_delete_view(request: HttpRequest, promo_id: int) -> HttpResponse:
    """Обрабатывает удаление выбранного промокода администратором

    Args:
        request:  входящий HTTP-запрос (POST)
        promo_id: идентификатор промокода

    Returns:
        редирект на список промокодов
    """
    try:
        code = CatalogAdminService.delete_promocode(promo_id)
        messages.success(request, CatalogMgmtMessages.PROMO_DELETED.format(code=code))
    except ValueError as err:
        messages.error(request, str(err))
    return redirect(RouteNames.PROMOCODES)


@role_required(RoleNames.ADMIN)
def admin_catalog_view(request: HttpRequest) -> HttpResponse:
    """Отображает справочники категорий и товаров с формами их добавления

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница управления справочниками
    """
    cat_form  = CategoryForm()
    prod_form = ProductForm()

    if request.method == 'POST':
        action = request.POST.get(CatalogMgmtActions.ACTION)
        if action == CatalogMgmtActions.CREATE_CATEGORY:
            cat_form = CategoryForm(request.POST)
            if cat_form.is_valid():
                try:
                    cat = CatalogAdminService.create_category(
                        name=cat_form.cleaned_data[CategoryFormFields.NAME],
                        parent=cat_form.cleaned_data[CategoryFormFields.PARENT],
                    )
                    messages.success(request, CatalogMgmtMessages.CATEGORY_CREATED.format(name=cat.name))
                    return redirect(RouteNames.ADMIN_CATALOG)
                except ValueError as err:
                    messages.error(request, str(err))


        elif action == CatalogMgmtActions.CREATE_PRODUCT:
            prod_form = ProductForm(request.POST)
            if prod_form.is_valid():
                prod = CatalogAdminService.create_product(
                    category=prod_form.cleaned_data[ProductFormFields.CATEGORY],
                    name=prod_form.cleaned_data[ProductFormFields.NAME],
                    description=prod_form.cleaned_data[ProductFormFields.DESCRIPTION],
                )
                messages.success(request, CatalogMgmtMessages.PRODUCT_CREATED.format(name=prod.name))
                return redirect(RouteNames.ADMIN_CATALOG)

    cat_page = Paginator(CatalogAdminService.get_categories(), PaginationConfig.DEFAULT_PAGE_SIZE).get_page(
    request.GET.get(PaginationParams.CAT_PAGE)
    )
    prod_page = Paginator(CatalogAdminService.get_recent_products(), PaginationConfig.DEFAULT_PAGE_SIZE).get_page(
        request.GET.get(PaginationParams.PROD_PAGE)
    )
    context = {
        ContextKeys.CATEGORIES:    cat_page,
        ContextKeys.PRODUCTS:      prod_page,
        ContextKeys.CATEGORY_FORM: cat_form,
        ContextKeys.PRODUCT_FORM:  prod_form,
        ContextKeys.CAT_EXTRA:     f'&{PaginationParams.PROD_PAGE}={prod_page.number}',
        ContextKeys.PROD_EXTRA:    f'&{PaginationParams.CAT_PAGE}={cat_page.number}',
    }

    return render(request, TemplatePaths.ADMIN_CATALOG, context)


@require_POST
@role_required(RoleNames.ADMIN)
def category_delete_view(request: HttpRequest, cat_id: int) -> HttpResponse:
    """Удаляет категорию с обработкой ограничения ON DELETE RESTRICT

    Args:
        request: входящий HTTP-запрос (POST)
        cat_id:  идентификатор категории

    Returns:
        редирект на страницу управления справочниками
    """
    try:
        CatalogAdminService.delete_category(cat_id)
        messages.success(request, CatalogMgmtMessages.CATEGORY_DELETED)
    except ValueError as err:
        messages.error(request, str(err))
    return redirect(RouteNames.ADMIN_CATALOG)


@require_POST
@role_required(RoleNames.ADMIN)
def product_delete_view(request: HttpRequest, prod_id: int) -> HttpResponse:
    """Удаляет карточку товара с обработкой ограничения ON DELETE RESTRICT

    Args:
        request: входящий HTTP-запрос (POST)
        prod_id: идентификатор товара

    Returns:
        редирект на страницу управления справочниками
    """
    try:
        CatalogAdminService.delete_product(prod_id)
        messages.success(request, CatalogMgmtMessages.PRODUCT_DELETED)
    except ValueError as err:
        messages.error(request, str(err))
    return redirect(RouteNames.ADMIN_CATALOG)
