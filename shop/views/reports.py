"""Содержит представления формирования и выгрузки аналитических отчетов"""

from datetime import date, timedelta

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils import timezone

from shop.constants.auth import RoleNames
from shop.constants.reports import (
    ExportConfig,
    ExportFormats,
    ReportCatalog,
    ReportDefaults,
    ReportKeys,
    ReportMessages,
    ReportParams,
)
from shop.constants.web import ContextKeys, TemplatePaths
from shop.decorators import role_required
from shop.services.auth import AuthService
from shop.services.exporter import ReportExporter
from shop.services.reports import ReportResult, ReportService


def _parse_date(raw_value: str | None, fallback: date) -> date:
    """Безопасно преобразует строку формата ГГГГ-ММ-ДД в объект date

    Args:
        raw_value: строковое значение даты
        fallback:  дата по умолчанию, если строка пустая

    Returns:
        объект date

    Raises:
        ValueError: если строка не соответствует формату даты
    """
    if not raw_value:
        return fallback
    try:
        return date.fromisoformat(raw_value)
    except ValueError as err:
        raise ValueError(ReportMessages.INVALID_DATE) from err


@role_required(RoleNames.ADMIN, RoleNames.SELLER)
def reports_dashboard_view(request: HttpRequest) -> HttpResponse:
    """Отображает панель аналитических отчетов и обрабатывает экспорт в CSV/PDF

    Args:
        request: входящий HTTP-запрос

    Returns:
        HTML-страница отчета либо файл выгрузки CSV или PDF
    """
    allowed_reports   = ReportService.get_allowed_reports(request.user)
    default_key       = allowed_reports[0][0] if allowed_reports else ReportKeys.REVENUE_BY_CATEGORY
    active_report_key = request.GET.get(ReportParams.REPORT, default_key)

    today        = timezone.localdate()
    default_from = today - timedelta(days=ReportDefaults.DAYS_BACK)
    raw_from     = request.GET.get(ReportParams.DATE_FROM)
    raw_to       = request.GET.get(ReportParams.DATE_TO)
    raw_thresh   = request.GET.get(ReportParams.THRESHOLD)
    export_fmt   = request.GET.get(ReportParams.EXPORT, ExportFormats.HTML)

    default_thresh = (
        ReportDefaults.LOW_STOCK_LIMIT
        if active_report_key == ReportKeys.LOW_STOCK
        else ReportDefaults.THRESHOLD_ZERO
    )

    report_data: ReportResult | None = None
    try:
        date_from = _parse_date(raw_from, default_from)
        date_to   = _parse_date(raw_to, today)
        if raw_thresh is None or raw_thresh == '':
            threshold = default_thresh
        elif raw_thresh.lstrip('-').isdigit():
            threshold = int(raw_thresh)
        else:
            raise ValueError(ReportMessages.INVALID_THRESHOLD)

        report_data = ReportService.execute_report(
            user=request.user,
            report_key=active_report_key,
            date_from=date_from,
            date_to=date_to,
            threshold=threshold,
        )

        role = AuthService.get_user_role(request.user) or RoleNames.SELLER
        if export_fmt == ExportFormats.CSV:
            content  = ReportExporter.to_csv(report_data, request.user.username, role)
            response = HttpResponse(content, content_type=ExportConfig.CSV_CONTENT_TYPE)
            response[ExportConfig.CONTENT_DISPOSITION] = ExportConfig.ATTACHMENT_TEMPLATE.format(
                report_key=active_report_key,
                ext=ExportFormats.CSV,
            )
            return response

        if export_fmt == ExportFormats.PDF:
            content  = ReportExporter.to_pdf(report_data, request.user.username, role)
            response = HttpResponse(content, content_type=ExportConfig.PDF_CONTENT_TYPE)
            response[ExportConfig.CONTENT_DISPOSITION] = ExportConfig.ATTACHMENT_TEMPLATE.format(
                report_key=active_report_key,
                ext=ExportFormats.PDF,
            )
            return response


    except ValueError as err:
        messages.error(request, str(err))
        date_from = default_from
        date_to   = today
        threshold = default_thresh

    active_meta = ReportCatalog.DEFINITIONS.get(active_report_key, {})
    context = {
        ContextKeys.REPORT_LIST:       allowed_reports,
        ContextKeys.ACTIVE_REPORT_KEY: active_report_key,
        ContextKeys.REPORT_DATA:       report_data,
        ContextKeys.REPORT_PARAMS: {
            ReportParams.DATE_FROM: date_from.strftime(ReportDefaults.DATE_FORMAT),
            ReportParams.DATE_TO:   date_to.strftime(ReportDefaults.DATE_FORMAT),
            ReportParams.THRESHOLD: threshold,
            'uses_dates':           active_meta.get('uses_dates', True),
            'threshold_label':      active_meta.get('threshold_label', 'Порог'),
        },
    }
    return render(request, TemplatePaths.REPORTS, context)