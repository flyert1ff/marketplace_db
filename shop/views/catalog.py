"""Содержит представления просмотра каталога и детальной карточки товара"""

from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect

from shop.forms.review import ReviewForm
from shop.constants.auth import RoleNames
from shop.constants.catalog import CatalogConfig, CatalogParams, CatalogSortConfig
from shop.constants.domain import DefaultValues
from shop.constants.web import ContextKeys, TemplatePaths, RouteNames
from shop.constants.review import ReviewFormFields, ReviewMessages
from shop.services.review import ReviewMessages, ReviewService
from shop.services.catalog import CatalogService
from shop.decorators import role_required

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
    if not raw_value or not raw_value.strip():
        return None
    try:
        val = Decimal(raw_value.strip())
        if not val.is_finite():
            return None
        return val
    except (InvalidOperation, TypeError):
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
        ContextKeys.PRODUCT:     product,
        ContextKeys.OFFERS:      offers,
        ContextKeys.REVIEWS:     reviews,
        ContextKeys.REVIEW_FORM: ReviewForm()
    }
    return render(request, TemplatePaths.PRODUCT_DETAIL, context)

@require_POST
@role_required(RoleNames.CUSTOMER)
def leave_review_view(request: HttpRequest, product_id: int) -> HttpResponse:
    """Обрабатывает отправку или обновление отзыва покупателя на товар

    Args:
        request:    входящий HTTP-запрос (POST)
        product_id: идентификатор товара

    Returns:
        редирект обратно на страницу карточки товара
    """
    form = ReviewForm(request.POST)
    if form.is_valid():
        try:
            ReviewService.save_review(
                user=request.user,
                product_id=product_id,
                rating=form.cleaned_data[ReviewFormFields.RATING],
                comment=form.cleaned_data[ReviewFormFields.COMMENT],
            )
            messages.success(request, ReviewMessages.REVIEW_SAVED)
        except ValueError as err:
            messages.error(request, str(err))
    else:
        messages.error(request, ReviewMessages.DB_ERROR)

    return redirect(RouteNames.PRODUCT_DETAIL, product_id=product_id)