"""Содержит представления управления резервным копированием для администратора"""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from shop.constants.web import PaginationConfig, PaginationParams
from shop.constants.auth import RoleNames
from shop.constants.backup import (
    BackupMessages,
    BackupStatusChoices,
    BackupTriggerChoices,
)
from shop.constants.web import ContextKeys, RouteNames, TemplatePaths
from shop.decorators import role_required
from shop.services.backup import BackupService


@role_required(RoleNames.ADMIN)
def backups_dashboard_view(request: HttpRequest) -> HttpResponse:
    """Отображает журнал операций резервного копирования и кнопку ручного запуска

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница управления резервными копиями
    """
    logs_qs  = BackupService.get_recent_logs()
    page_obj = Paginator(logs_qs, PaginationConfig.DEFAULT_PAGE_SIZE).get_page(
        request.GET.get(PaginationParams.PAGE)
    )
    context = {
        ContextKeys.BACKUP_LOGS:          page_obj,
        ContextKeys.BACKUP_FAILED_EXISTS: BackupService.has_latest_failure(),
    }
    return render(request, TemplatePaths.BACKUPS, context)


@require_POST
@role_required(RoleNames.ADMIN)
def backup_run_view(request: HttpRequest) -> HttpResponse:
    """Запускает создание резервной копии по команде администратора из интерфейса

    Args:
        request: входящий HTTP-запрос (POST)

    Returns:
        редирект на страницу журнала резервных копий с уведомлением
    """
    log = BackupService.create_and_upload_backup(
        trigger_type=BackupTriggerChoices.MANUAL,
        user=request.user,
    )
    if log.status == BackupStatusChoices.SUCCESS:
        messages.success(
            request,
            BackupMessages.BACKUP_SUCCESS.format(filename=log.filename, size=log.file_size_bytes),
        )
    else:
        messages.error(
            request,
            BackupMessages.BACKUP_FAILED.format(error=log.error_message),
        )
    return redirect(RouteNames.BACKUPS)