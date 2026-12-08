"""Содержит промежуточные обработчики HTTP-запросов приложения"""

from typing import Callable

from django.contrib import messages
from django.contrib.auth import logout
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect

from shop.constants.web import RouteNames, WebMessages


class ActiveUserMiddleware:
    """Принудительно завершает сеанс заблокированного пользователя на каждом запросе

    Attributes:
        _get_response: следующий обработчик в цепочке middleware
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        """Инициализирует middleware ссылкой на следующий обработчик

        Args:
            get_response: функция получения ответа от следующего слоя
        """
        self._get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        """Проверяет активность пользователя и сбрасывает сеанс при блокировке

        Args:
            request: входящий HTTP-запрос

        Returns:
            HTTP-ответ приложения или редирект на страницу входа
        """
        if request.user.is_authenticated and not request.user.is_active:
            logout(request)
            messages.error(request, WebMessages.ACCOUNT_BLOCKED)
            return redirect(RouteNames.LOGIN)

        return self._get_response(request)