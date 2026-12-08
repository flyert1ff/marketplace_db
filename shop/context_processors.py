"""Содержит процессоры контекста для передачи общих данных в шаблоны"""

from typing import Any

from django.http import HttpRequest

from shop.constants.auth import RoleNames
from shop.constants.web import ContextKeys
from shop.services.auth import AuthService


def role_context(request: HttpRequest) -> dict[str, Any]:
    """Добавляет текущую роль пользователя и константы ролей в контекст шаблона

    Args:
        request: входящий HTTP-запрос

    Returns:
        словарь с ролью пользователя и справочником ролей
    """
    return {
        ContextKeys.USER_ROLE:  AuthService.get_user_role(request.user),
        ContextKeys.ROLE_NAMES: RoleNames,
    }