"""Содержит представления аутентификации, смены пароля и управления пользователями"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from shop.constants.web import PaginationConfig, PaginationParams
from shop.constants.auth import RoleNames
from shop.constants.web import (
    ContextKeys,
    RouteNames,
    TemplatePaths,
    UserQueryFields,
    WebMessages,
)
from shop.decorators import role_required
from shop.services.auth import AuthService
from shop.services.dashboard import DashboardService

class ShopLoginView(LoginView):
    """Отображает форму входа в систему и выполняет аутентификацию

    Attributes:
        template_name:               путь к шаблону страницы входа
        redirect_authenticated_user: флаг перенаправления уже вошедших пользователей
    """

    template_name               = TemplatePaths.LOGIN
    redirect_authenticated_user = True


class ShopPasswordChangeView(SuccessMessageMixin, PasswordChangeView):
    """Обеспечивает смену пароля текущего пользователя с уведомлением

    Attributes:
        template_name:   путь к шаблону смены пароля
        success_url:     маршрут перенаправления после успешного изменения
        success_message: текст уведомления об успешной смене пароля
    """

    template_name   = TemplatePaths.PASSWORD_CHANGE
    success_url     = reverse_lazy(RouteNames.HOME)
    success_message = WebMessages.PASSWORD_CHANGED

@login_required
def home_view(request: HttpRequest) -> HttpResponse:
    """Отображает стартовую панель пользователя со статистикой согласно его роли

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная главная страница с KPI-карточками
    """
    stats = DashboardService.get_stats_for_user(request.user)
    return render(request, TemplatePaths.HOME, {ContextKeys.STATS: stats})

@role_required(RoleNames.ADMIN)
def user_list_view(request: HttpRequest) -> HttpResponse:
    """Отображает список пользователей системы для управления блокировкой

    Args:
        request: входящий HTTP-запрос

    Returns:
        страница со списком учетных записей и их статусами
    """
    users_qs = User.objects.prefetch_related(UserQueryFields.GROUPS).order_by(UserQueryFields.USERNAME)
    page_obj = Paginator(users_qs, PaginationConfig.DEFAULT_PAGE_SIZE).get_page(
        request.GET.get(PaginationParams.PAGE)
    )
    return render(request, TemplatePaths.USER_LIST, {ContextKeys.USERS: page_obj})



@require_POST
@role_required(RoleNames.ADMIN)
def user_toggle_block_view(request: HttpRequest, user_id: int) -> HttpResponse:
    """Переключает блокировку выбранного пользователя администратором

    Args:
        request: входящий HTTP-запрос (POST)
        user_id: идентификатор целевой учетной записи

    Returns:
        редирект обратно на список пользователей
    """
    try:
        is_active = AuthService.toggle_user_active(request.user, user_id)
        msg = WebMessages.USER_ACTIVATED if is_active else WebMessages.USER_DEACTIVATED
        messages.success(request, msg)
    except (PermissionDenied, ValueError) as err:
        messages.error(request, str(err))

    return redirect(RouteNames.USER_LIST)