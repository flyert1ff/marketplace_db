"""Содержит представления импорта прайс-листов из CSV и внешнего API"""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from shop.constants.auth import RoleNames
from shop.constants.import_data import ImportConfig, ImportMessages, ImportParams
from shop.constants.web import ContextKeys, TemplatePaths
from shop.decorators import role_required
from shop.services.catalog import CatalogService
from shop.services.importer import ImportReport, OfferImportService


@role_required(RoleNames.SELLER)
def seller_import_view(request: HttpRequest) -> HttpResponse:
    """Отображает форму импорта и выполняет загрузку данных с выводом протокола

    Args:
        request: входящий HTTP-запрос

    Returns:
        отрендеренная HTML-страница импорта и протокола ошибок
    """
    report: ImportReport | None = None

    if request.method == 'POST':
        source_type = request.POST.get(ImportParams.SOURCE_TYPE)
        strict_mode = request.POST.get(ImportParams.STRICT_MODE) == ImportParams.CHECKBOX_ON

        try:
            if source_type == ImportParams.SOURCE_CSV:
                report = OfferImportService.import_from_csv(
                    request.user,
                    request.FILES.get(ImportParams.CSV_FILE),
                    strict_mode=strict_mode,
                )
            elif source_type == ImportParams.SOURCE_API:
                raw_cat_id = request.POST.get(ImportParams.CATEGORY_ID)
                cat_id     = int(raw_cat_id) if raw_cat_id and raw_cat_id.isdigit() else None
                report     = OfferImportService.import_from_api(
                    request.user,
                    cat_id,
                    strict_mode=strict_mode,
                )

            if report is not None:
                if report.rolled_back:
                    messages.error(request, ImportMessages.ROLLBACK_NOTICE)
                else:
                    messages.success(
                        request,
                        ImportMessages.IMPORT_DONE.format(
                            total=report.total,
                            created=report.created,
                            updated=report.updated,
                            rejected=len(report.rejected),
                        ),
                    )
        except ValueError as err:
            messages.error(request, str(err))

    context = {
        ContextKeys.CATEGORIES:    CatalogService.get_categories(),
        ContextKeys.IMPORT_REPORT: report,
    }
    return render(request, TemplatePaths.SELLER_IMPORT, context)


@role_required(RoleNames.SELLER)
def sample_csv_download_view(request: HttpRequest) -> HttpResponse:
    """Генерирует и отдает тестовый CSV-файл для демонстрации импорта и ошибок

    Args:
        request: входящий HTTP-запрос

    Returns:
        HTTP-ответ с вложенным CSV-файлом
    """
    csv_content = OfferImportService.build_sample_csv()
    response    = HttpResponse(
        csv_content.encode(ImportConfig.ENCODING),
        content_type=ImportConfig.CONTENT_TYPE_CSV,
    )
    response[ImportConfig.CONTENT_DISPOSITION] = ImportConfig.ATTACHMENT_HEADER.format(
        filename=ImportConfig.SAMPLE_FILENAME
    )
    return response