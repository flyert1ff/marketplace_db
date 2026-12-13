"""Содержит сервисный слой экспорта отчетов в форматы CSV и PDF"""

import csv
import io
from pathlib import Path
from xml.sax.saxutils import escape

from django.conf import settings
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from shop.constants.reports import ExportConfig, ReportDefaults, ReportMessages
from shop.services.reports import ReportResult


class ReportExporter:
    """Инкапсулирует преобразование результатов отчета в файлы CSV и PDF"""

    @staticmethod
    def to_csv(report: ReportResult, username: str, role: str) -> bytes:
        """Формирует содержимое CSV-файла в кодировке UTF-8 с метаданными отчета

        Args:
            report:   сформированный результат отчета
            username: логин пользователя
            role:     роль пользователя

        Returns:
            байтовая строка CSV в кодировке UTF-8 с BOM
        """
        buffer    = io.StringIO()
        writer    = csv.writer(buffer)
        timestamp = timezone.localtime().strftime(ReportDefaults.DATETIME_DISPLAY)
        author    = ExportConfig.USER_DISPLAY_FMT.format(username=username, role=role)

        writer.writerow([ExportConfig.META_LABEL_TITLE, report.title])
        writer.writerow([ExportConfig.META_LABEL_PARAMS, report.params_summary])
        writer.writerow([ExportConfig.META_LABEL_CREATED_AT, timestamp])
        writer.writerow([ExportConfig.META_LABEL_USER, author])
        writer.writerow([])
        writer.writerow(report.columns)

        for row in report.rows:
            writer.writerow(row)

        return buffer.getvalue().encode(ExportConfig.CSV_ENCODING)

    @staticmethod
    def to_pdf(report: ReportResult, username: str, role: str) -> bytes:
        """Формирует PDF-документ с таблицей отчета, метаданными и кириллицей

        Args:
            report:   сформированный результат отчета
            username: логин пользователя
            role:     роль пользователя

        Returns:
            байтовое содержимое сгенерированного PDF-документа
        """
        ReportExporter._register_cyrillic_font()

        buffer    = io.BytesIO()
        doc       = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            leftMargin=ExportConfig.PDF_MARGIN,
            rightMargin=ExportConfig.PDF_MARGIN,
            topMargin=ExportConfig.PDF_MARGIN,
            bottomMargin=ExportConfig.PDF_MARGIN,
        )
        timestamp = timezone.localtime().strftime(ReportDefaults.DATETIME_DISPLAY)
        author    = ExportConfig.USER_DISPLAY_FMT.format(username=username, role=role)

        title_style = ParagraphStyle(
            'ReportTitle',
            fontName=ExportConfig.FONT_NAME,
            fontSize=ExportConfig.PDF_FONT_SIZE_TITLE,
            leading=18,
        )
        meta_style = ParagraphStyle(
            'ReportMeta',
            fontName=ExportConfig.FONT_NAME,
            fontSize=ExportConfig.PDF_FONT_SIZE_META,
            leading=13,
        )
        cell_style = ParagraphStyle(
            'ReportCell',
            fontName=ExportConfig.FONT_NAME,
            fontSize=ExportConfig.PDF_FONT_SIZE_TABLE,
            leading=10,
        )
        header_style = ParagraphStyle(
            'ReportHeader',
            fontName=ExportConfig.FONT_NAME,
            fontSize=ExportConfig.PDF_FONT_SIZE_TABLE,
            leading=10,
            textColor=colors.HexColor(ExportConfig.PDF_HEADER_FG),
        )


        elements = [
            Paragraph(escape(report.title), title_style),
            Spacer(1, 8),
            Paragraph(f'{ExportConfig.META_LABEL_PARAMS}: {escape(report.params_summary)}', meta_style),
            Paragraph(f'{ExportConfig.META_LABEL_CREATED_AT}: {timestamp}', meta_style),
            Paragraph(f'{ExportConfig.META_LABEL_USER}: {escape(author)}', meta_style),
            Spacer(1, 12),
        ]

        table_data = [[Paragraph(escape(col), header_style) for col in report.columns]]
        for row in report.rows:
            table_data.append([Paragraph(escape(str(val)), cell_style) for val in row])

        col_width = doc.width / max(len(report.columns), 1)
        table     = Table(table_data, colWidths=[col_width] * len(report.columns), repeatRows=1)
        table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(ExportConfig.PDF_HEADER_BG)),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor(ExportConfig.PDF_GRID_COLOR)),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor(ExportConfig.PDF_ROW_ALT_BG)]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ])
        )
        elements.append(table)
        doc.build(elements)
        return buffer.getvalue()

    @staticmethod
    def _register_cyrillic_font() -> None:
        """Регистрирует TrueType-шрифт с поддержкой кириллицы в движке ReportLab

        Raises:
            FileNotFoundError: если файл шрифта отсутствует в каталоге ресурсов
        """
        if ExportConfig.FONT_NAME in pdfmetrics.getRegisteredFontNames():
            return

        font_path = Path(settings.BASE_DIR).joinpath(*ExportConfig.FONT_REL_PATH)
        if not font_path.exists():
            raise FileNotFoundError(ReportMessages.FONT_MISSING)

        pdfmetrics.registerFont(TTFont(ExportConfig.FONT_NAME, str(font_path)))