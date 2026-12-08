"""Содержит декораторы проверки ролевых полномочий на уровне представлений"""

from functools import wraps
from typing import Callable

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse

from shop.constants.web import WebMessages
from shop.services.auth import AuthService


def role_required(*allowed_roles: str) -> Callable:
    """Ограничивает доступ к представлению списком разрешенных ролей

    Args:
        allowed_roles: перечень наименований ролей, которым разрешен доступ

    Returns:
        декоратор для оборачивания функции-представления
    """

    def decorator(view_func: Callable) -> Callable:
        """Оборачивает целевое представление проверкой аутентификации и роли

        Args:
            view_func: защищаемая функция-представление

        Returns:
            функция-обертка с проверкой прав доступа
        """

        @wraps(view_func)
        def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            """Проверяет сессию и принадлежность пользователя к разрешенным ролям

            Args:
                request: входящий HTTP-запрос
                args:    позиционные аргументы маршрута
                kwargs:  именованные аргументы маршрута

            Returns:
                результат работы представления или редирект на вход

            Raises:
                PermissionDenied: если роль пользователя отсутствует в списке разрешенных
            """
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())

            current_role = AuthService.get_user_role(request.user)
            if current_role not in allowed_roles:
                raise PermissionDenied(WebMessages.ACCESS_DENIED)

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator