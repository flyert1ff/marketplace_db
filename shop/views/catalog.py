"""Содержит представления просмотра каталога и детальной карточки товара"""

from decimal import Decimal, InvalidOperation

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from shop.constants.catalog import CatalogConfig, CatalogParams, CatalogSortConfig
from shop.constants.domain import DefaultValues
from shop.constants.web import ContextKeys, TemplatePaths
from shop.services.catalog import CatalogService


def _parse_optional_int(raw_value: str | None) -> int | None:
    """Безопасно преобразует строковый параметр в целое число

    Args:
        raw_value: исходная строка из параметров запроса

    Returns:
        целое число или None при некорректном значении
    """
    if not raw_value:
        return None
    try:
        return int(raw_value)
    except ValueError:
        return None


def _parse_optional_decimal(raw_value: str | None) -> Decimal | None:
    """Безопасно преобразует строковый параметр в десятичное число

    Args:
        raw_value: исходная строка из параметров запроса

    Returns:
        объект Decimal или None при некорректном значении
    """
    if not raw_value:
        return None
    try:
        return Decimal(raw_value)
    except InvalidOperation:
        return None


@login_required
def catalog_list_view(request: HttpRequest) -> HttpResponse:
    """Отображает страницу каталога с поиском, фильтрацией, сортировкой и пагинацией

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница каталога предложений
    """
    search_query = request.GET.get(CatalogParams.SEARCH, DefaultValues.EMPTY_STRING).strip()
    raw_category = request.GET.get(CatalogParams.CATEGORY)
    raw_min      = request.GET.get(CatalogParams.MIN_PRICE)
    raw_max      = request.GET.get(CatalogParams.MAX_PRICE)
    sort_key     = request.GET.get(CatalogParams.SORT, CatalogSortConfig.DEFAULT_KEY)
    page_number  = request.GET.get(CatalogParams.PAGE)

    offers = CatalogService.get_filtered_offers(
        search_query=search_query,
        category_id=_parse_optional_int(raw_category),
        min_price=_parse_optional_decimal(raw_min),
        max_price=_parse_optional_decimal(raw_max),
        sort_key=sort_key,
    )

    paginator = Paginator(offers, CatalogConfig.PAGE_SIZE)
    page_obj  = paginator.get_page(page_number)

    context = {
        ContextKeys.PAGE_OBJ:     page_obj,
        ContextKeys.CATEGORIES:   CatalogService.get_categories(),
        ContextKeys.SORT_OPTIONS: CatalogSortConfig.CHOICES,
        ContextKeys.FILTERS: {
            CatalogParams.SEARCH:    search_query,
            CatalogParams.CATEGORY:  raw_category or DefaultValues.EMPTY_STRING,
            CatalogParams.MIN_PRICE: raw_min or DefaultValues.EMPTY_STRING,
            CatalogParams.MAX_PRICE: raw_max or DefaultValues.EMPTY_STRING,
            CatalogParams.SORT:      sort_key,
        },
    }
    return render(request, TemplatePaths.CATALOG_LIST, context)


@login_required
def product_detail_view(request: HttpRequest, product_id: int) -> HttpResponse:
    """Отображает детальную карточку товара, список продавцов и отзывы

    Args:
        request:    входящий HTTP-запрос
        product_id: идентификатор запрашиваемого товара

    Returns:
        отрендеренная HTML-страница карточки товара
    """
    product, offers, reviews = CatalogService.get_product_detail(product_id)
    context = {
        ContextKeys.PRODUCT: product,
        ContextKeys.OFFERS:  offers,
        ContextKeys.REVIEWS: reviews,
    }
    return render(request, TemplatePaths.PRODUCT_DETAIL, context)