"""Содержит сервисный слой выполнения параметризованных аналитических отчетов"""

from dataclasses import dataclass
from datetime import date
from typing import Any

from django.contrib.auth.models import AbstractBaseUser
from django.core.exceptions import PermissionDenied
from django.db import connection

from shop.constants.auth import RoleNames
from shop.constants.reports import (
    ExportConfig,
    ReportCatalog,
    ReportKeys,
    ReportMessages,
    ReportSqlQueries,
)
from shop.services.auth import AuthService


@dataclass
class ReportResult:
    """Описывает результат выполнения аналитического отчета и его метаданные

    Attributes:
        key:            идентификатор отчета
        title:          человекочитаемое название отчета
        columns:        заголовки столбцов таблицы
        rows:           список строк с результатами выборки
        params_summary: текстовое описание примененных параметров фильтрации
    """

    key:            str
    title:          str
    columns:        tuple[str, ...]
    rows:           list[tuple[Any, ...]]
    params_summary: str


class ReportService:
    """Инкапсулирует выполнение параметризованных SQL-отчетов с учетом RBAC"""

    @staticmethod
    def get_allowed_reports(user: AbstractBaseUser) -> list[tuple[str, dict[str, Any]]]:
        """Возвращает перечень отчетов, доступных роли текущего пользователя

        Args:
            user: аутентифицированный пользователь

        Returns:
            список пар (ключ_отчета, метаданные_отчета)
        """
        role = AuthService.get_user_role(user)
        return [
            (key, meta)
            for key, meta in ReportCatalog.DEFINITIONS.items()
            if role in meta['roles']
        ]

    @staticmethod
    def execute_report(
        user: AbstractBaseUser,
        report_key: str,
        date_from: date,
        date_to: date,
        threshold: int,
    ) -> ReportResult:
        """Проверяет доступ, параметры и выполняет SQL-запрос выбранного отчета

        Args:
            user:       инициатор формирования отчета
            report_key: ключ выбранного отчета
            date_from:  начало отчетного периода
            date_to:    конец отчетного периода
            threshold:  числовой порог фильтрации (выручка, заказы или остаток)

        Returns:
            объект ReportResult со строками результата и метаданными

        Raises:
            ValueError:       при некорректном ключе отчета, датах или пороге
            PermissionDenied: при попытке доступа к отчету без нужной роли
        """
        meta = ReportCatalog.DEFINITIONS.get(report_key)
        if meta is None:
            raise ValueError(ReportMessages.UNKNOWN_REPORT)

        role = AuthService.get_user_role(user)
        if role not in meta['roles']:
            raise PermissionDenied(ReportMessages.ACCESS_DENIED)

        if threshold < 0:
            raise ValueError(ReportMessages.INVALID_THRESHOLD)

        if meta['uses_dates'] and date_from > date_to:
            raise ValueError(ReportMessages.INVALID_DATE_RANGE)

        sql_query, sql_params, params_summary = ReportService._build_query_args(
            user, role, report_key, date_from, date_to, threshold
        )

        with connection.cursor() as cursor:
            cursor.execute(sql_query, sql_params)
            rows = cursor.fetchall()

        return ReportResult(
            key=report_key,
            title=meta['title'],
            columns=meta['columns'],
            rows=rows,
            params_summary=params_summary,
        )

    @staticmethod
    def _build_query_args(
        user: AbstractBaseUser,
        role: str | None,
        report_key: str,
        date_from: date,
        date_to: date,
        threshold: int,
    ) -> tuple[str, list[Any], str]:
        """Подбирает SQL-шаблон и список параметров для подготовленного выражения


        Args:
            user:       текущий пользователь
            role:       роль пользователя
            report_key: идентификатор отчета
            date_from:  дата начала
            date_to:    дата окончания
            threshold:  числовой порог

        Returns:
            кортеж из текста SQL-запроса, списка параметров и описания параметров
        """
        if report_key == ReportKeys.LOW_STOCK:
            seller_user_id = user.pk if role == RoleNames.SELLER else None
            summary        = ExportConfig.PARAMS_STOCK_FMT.format(threshold=threshold)
            return ReportSqlQueries.LOW_STOCK, [threshold, seller_user_id, seller_user_id], summary

        summary = ExportConfig.PARAMS_PERIOD_FMT.format(
            date_from=date_from.isoformat(),
            date_to=date_to.isoformat(),
            threshold=threshold,
        )
        query_map = {
            ReportKeys.REVENUE_BY_CATEGORY: ReportSqlQueries.REVENUE_BY_CATEGORY,
            ReportKeys.TOP_SELLERS:         ReportSqlQueries.TOP_SELLERS,
            ReportKeys.PROMOCODES:          ReportSqlQueries.PROMOCODES,
            ReportKeys.CUSTOMER_ACTIVITY:   ReportSqlQueries.CUSTOMER_ACTIVITY,
        }
        return query_map[report_key], [date_from, date_to, threshold], summary
