"""Содержит представления оформления заказа и просмотра истории покупок"""

from django.contrib import messages
from django.db import IntegrityError, DataError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from shop.constants.web import PaginationConfig, PaginationParams
from shop.constants.auth import RoleNames
from shop.constants.domain import DefaultValues
from shop.constants.order import OrderMessages, OrderParams
from shop.constants.web import ContextKeys, RouteNames, TemplatePaths
from shop.decorators import role_required
from shop.services.order import OrderService


@require_POST
@role_required(RoleNames.CUSTOMER)
def place_order_view(request: HttpRequest, offer_id: int) -> HttpResponse:
    """Обрабатывает POST-запрос на покупку товара и перехватывает ошибки СУБД

    Args:
        request:  входящий HTTP-запрос
        offer_id: идентификатор выбранного торгового предложения

    Returns:
        редирект на историю заказов или обратно на страницу товара при ошибке
    """
    raw_qty    = request.POST.get(OrderParams.QUANTITY, DefaultValues.EMPTY_STRING)
    promo_code = request.POST.get(OrderParams.PROMO_CODE, DefaultValues.EMPTY_STRING).strip()

    try:
        quantity = int(raw_qty)
    except ValueError:
        messages.error(request, OrderMessages.INVALID_QUANTITY)
        return redirect(request.META.get('HTTP_REFERER') or RouteNames.CATALOG)

    try:
        order = OrderService.place_order(request.user, offer_id, quantity, promo_code)
        messages.success(
            request,
            OrderMessages.ORDER_CREATED.format(order_id=order.pk, total=order.total_amount),
        )
        return redirect(RouteNames.MY_ORDERS)
    except ValueError as err:
        messages.error(request, str(err))
    except (IntegrityError, DataError):
        messages.error(request, OrderMessages.DB_INTEGRITY_ERROR)

    return redirect(request.META.get('HTTP_REFERER') or RouteNames.CATALOG)


@role_required(RoleNames.CUSTOMER)
def my_orders_view(request: HttpRequest) -> HttpResponse:
    """Отображает историю заказов текущего покупателя

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница со списком заказов и их позиций
    """
    orders_qs = OrderService.get_customer_orders(request.user)
    page_obj  = Paginator(orders_qs, PaginationConfig.ORDERS_PAGE_SIZE).get_page(
        request.GET.get(PaginationParams.PAGE)
    )
    return render(request, TemplatePaths.MY_ORDERS, {ContextKeys.ORDERS: page_obj})

@require_POST
@role_required(RoleNames.CUSTOMER)
def pay_order_view(request: HttpRequest, order_id: int) -> HttpResponse:
    """Обрабатывает оплату созданного заказа покупателем

    Args:
        request:  входящий HTTP-запрос (POST)
        order_id: идентификатор заказа

    Returns:
        редирект на список заказов с уведомлением
    """
    try:
        order = OrderService.pay_order(request.user, order_id)
        messages.success(request, OrderMessages.ORDER_PAID.format(order_id=order.pk))
    except (ValueError, IntegrityError, DataError) as err:
        messages.error(request, str(err))
    return redirect(RouteNames.MY_ORDERS)


@require_POST
@role_required(RoleNames.CUSTOMER)
def cancel_order_view(request: HttpRequest, order_id: int) -> HttpResponse:
    """Обрабатывает отмену заказа с возвратом товаров на склад

    Args:
        request:  входящий HTTP-запрос (POST)
        order_id: идентификатор заказа

    Returns:
        редирект на список заказов с уведомлением
    """
    try:
        order = OrderService.cancel_order(request.user, order_id)
        messages.success(request, OrderMessages.ORDER_CANCELLED.format(order_id=order.pk))
    except (ValueError, IntegrityError, DataError) as err:
        messages.error(request, str(err))
    return redirect(RouteNames.MY_ORDERS)