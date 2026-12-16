"""Содержит сервисный слой пакетного импорта предложений из CSV и внешнего API"""

import csv
import io
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from django.contrib.auth.models import AbstractBaseUser
from django.core.files.uploadedfile import UploadedFile
from django.db import IntegrityError, transaction, DataError

from shop.constants.domain import DefaultValues, FieldLengths, DomainBounds
from shop.constants.import_data import (
    ApiJsonKeys,
    ImportColumns,
    ImportConfig,
    ImportMessages,
    ImportSampleData,
)
from shop.models import Category, Product, ProductOffer, Seller
from shop.services.seller import SellerOfferService


@dataclass
class RejectedRow:
    """Описывает отклоненную при импорте запись и причину отклонения

    Attributes:
        row_number: порядковый номер строки или элемента
        item_name:  название товара из входных данных
        reason:     текстовое описание причины отклонения
    """

    row_number: int
    item_name:  str
    reason:     str


@dataclass
class ImportReport:
    """Описывает итоговый протокол выполненной операции импорта

    Attributes:
        total:       общее количество обработанных записей
        created:     количество созданных предложений
        updated:     количество обновленных предложений
        rejected:    список отклоненных записей с причинами
        rolled_back: флаг полного отката транзакции в строгом режиме
    """

    total:       int
    created:     int
    updated:     int
    rejected:    list[RejectedRow]
    rolled_back: bool = False


class OfferImportService:
    """Инкапсулирует загрузку торговых предложений из внешних источников"""

    @staticmethod
    @transaction.atomic
    def import_from_csv(
        user: AbstractBaseUser,
        uploaded_file: UploadedFile | None,
        strict_mode: bool = False,
    ) -> ImportReport:
        """Импортирует торговые предложения из CSV-файла со сверкой справочника товаров

        Args:
            user:          аутентифицированный пользователь-продавец
            uploaded_file: загруженный файл формата CSV
            strict_mode:   флаг полного отката транзакции при наличии ошибок

        Returns:
            структурированный протокол загрузки ImportReport

        Raises:
            ValueError: если файл отсутствует, некорректен по размеру, формату или структуре
        """
        seller = SellerOfferService.get_seller_for_user(user)
        rows   = OfferImportService._read_csv_rows(uploaded_file)

        created_cnt = 0
        updated_cnt = 0
        rejected: list[RejectedRow] = []

        for idx, row in enumerate(rows, start=ImportConfig.FIRST_DATA_ROW_NUM):
            raw_name  = (row.get(ImportColumns.PRODUCT_NAME) or DefaultValues.EMPTY_STRING).strip()
            raw_price = (row.get(ImportColumns.PRICE) or DefaultValues.EMPTY_STRING).strip()
            raw_stock = (row.get(ImportColumns.STOCK_QUANTITY) or DefaultValues.EMPTY_STRING).strip()

            err_reason = OfferImportService._validate_csv_name(raw_name)
            if err_reason:
                rejected.append(RejectedRow(idx, raw_name, err_reason))
                continue

            product = Product.objects.filter(name=raw_name).first()
            if product is None:
                rejected.append(RejectedRow(idx, raw_name, ImportMessages.PRODUCT_NOT_FOUND))
                continue

            parsed = OfferImportService._parse_offer_numbers(raw_price, raw_stock)
            if isinstance(parsed, str):
                rejected.append(RejectedRow(idx, raw_name, parsed))
                continue

            price, stock = parsed
            created_cnt, updated_cnt = OfferImportService._save_offer_savepoint(
                seller, product, price, stock, idx, raw_name, created_cnt, updated_cnt, rejected
            )

        return OfferImportService._finalize_report(
            len(rows), created_cnt, updated_cnt, rejected, strict_mode
        )


    @staticmethod
    @transaction.atomic
    def import_from_api(
        user: AbstractBaseUser,
        category_id: int | None,
        strict_mode: bool = False,
    ) -> ImportReport:
        """Загружает товары и предложения из внешнего API в выбранную категорию

        Args:
            user:        аутентифицированный пользователь-продавец
            category_id: идентификатор целевой категории из справочника
            strict_mode: флаг полного отката транзакции при наличии ошибок

        Returns:
            структурированный протокол загрузки ImportReport

        Raises:
            ValueError: если категория не найдена или внешний API недоступен
        """
        seller   = SellerOfferService.get_seller_for_user(user)
        category = Category.objects.filter(pk=category_id).first() if category_id else None
        if category is None:
            raise ValueError(ImportMessages.CATEGORY_NOT_FOUND)

        items = OfferImportService._fetch_api_items()

        created_cnt = 0
        updated_cnt = 0
        rejected: list[RejectedRow] = []

        for idx, item in enumerate(items, start=1):
            raw_title = str(item.get(ApiJsonKeys.TITLE, DefaultValues.EMPTY_STRING)).strip()
            title     = raw_title[:FieldLengths.NAME_LONG]
            desc      = str(item.get(ApiJsonKeys.DESCRIPTION, DefaultValues.EMPTY_STRING))
            raw_price = str(item.get(ApiJsonKeys.PRICE, DefaultValues.EMPTY_STRING))
            raw_stock = str(item.get(ApiJsonKeys.STOCK, DefaultValues.EMPTY_STRING))

            if not title:
                rejected.append(RejectedRow(idx, title, ImportMessages.EMPTY_NAME))
                continue

            parsed = OfferImportService._parse_offer_numbers(raw_price, raw_stock)
            if isinstance(parsed, str):
                rejected.append(RejectedRow(idx, title, parsed))
                continue

            price, stock = parsed
            try:
                with transaction.atomic():
                    product, _ = Product.objects.get_or_create(
                        name=title,
                        defaults={'category': category, 'description': desc},
                    )
                    _, created = ProductOffer.objects.update_or_create(
                        product=product,
                        seller=seller,
                        defaults={'price': price, 'stock_quantity': stock},
                    )
                if created:
                    created_cnt += 1
                else:
                    updated_cnt += 1
            except (DataError, IntegrityError):
                rejected.append(RejectedRow(idx, title, ImportMessages.DB_ERROR))

        return OfferImportService._finalize_report(
            len(items), created_cnt, updated_cnt, rejected, strict_mode
        )

    @staticmethod
    def build_sample_csv() -> str:
        """Формирует содержимое тестового CSV с валидными и ошибочными строками

        Returns:
            строка в формате CSV с заголовками и демонстрационными записями
        """
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=ImportConfig.CSV_DELIMITER)
        writer.writerow(ImportColumns.REQUIRED)

        products = list(Product.objects.values_list('name', flat=True)[:ImportConfig.SAMPLE_VALID_COUNT])
        for name in products:
            writer.writerow([name, ImportSampleData.VALID_PRICE, ImportSampleData.VALID_STOCK])

        writer.writerow([ImportSampleData.BAD_PRODUCT, ImportSampleData.VALID_PRICE, ImportSampleData.VALID_STOCK])
        if products:
            writer.writerow([products[0], ImportSampleData.BAD_PRICE, ImportSampleData.VALID_STOCK])
            writer.writerow([products[0], ImportSampleData.VALID_PRICE, ImportSampleData.BAD_STOCK])

        return buffer.getvalue()

    @staticmethod
    def _read_csv_rows(uploaded_file: UploadedFile | None) -> list[dict[str, str]]:
        """Валидирует файл и считывает строки словарями из CSV

        Args:
            uploaded_file: загруженный пользователем файл


        Returns:
            список словарей со значениями колонок

        Raises:
            ValueError: при нарушении ограничений формата, размера, кодировки или заголовков
        """
        if uploaded_file is None:
            raise ValueError(ImportMessages.NO_FILE)
        if not uploaded_file.name.lower().endswith(ImportConfig.ALLOWED_EXTENSION):
            raise ValueError(ImportMessages.BAD_EXTENSION)
        if uploaded_file.size > ImportConfig.MAX_FILE_SIZE_BYTES:
            raise ValueError(ImportMessages.FILE_TOO_LARGE)

        try:
            content = uploaded_file.read().decode(ImportConfig.ENCODING)
        except UnicodeDecodeError as err:
            raise ValueError(ImportMessages.BAD_ENCODING) from err

        reader = csv.DictReader(io.StringIO(content), delimiter=ImportConfig.CSV_DELIMITER)
        if not reader.fieldnames or not all(col in reader.fieldnames for col in ImportColumns.REQUIRED):
            raise ValueError(ImportMessages.BAD_HEADERS)

        return list(reader)

    @staticmethod
    def _validate_csv_name(name: str) -> str | None:
        """Проверяет наименование товара на пустоту и признаки CSV-инъекции

        Args:
            name: проверяемое название товара

        Returns:
            текст ошибки или None при успешной проверке
        """
        if not name:
            return ImportMessages.EMPTY_NAME
        if name.startswith(ImportConfig.DANGEROUS_CSV_PREFIXES):
            return ImportMessages.CSV_INJECTION
        return None

    @staticmethod
    def _parse_offer_numbers(raw_price: str, raw_stock: str) -> tuple[Decimal, int] | str:
        """Преобразует и проверяет корректность цены и складского остатка

        Args:
            raw_price: строковое значение цены
            raw_stock: строковое значение остатка

        Returns:
            кортеж (цена, остаток) либо текст ошибки валидации
        """
        try:
            price = Decimal(raw_price)
            if not price.is_finite() or price <= ImportConfig.MIN_PRICE_EXCLUSIVE or price > DomainBounds.MAX_PRICE:
                return ImportMessages.INVALID_PRICE
        except InvalidOperation:
            return ImportMessages.INVALID_PRICE
        if price <= ImportConfig.MIN_PRICE_EXCLUSIVE:
            return ImportMessages.INVALID_PRICE

        try:
            stock = int(raw_stock)
            if stock < ImportConfig.MIN_STOCK or stock > DomainBounds.MAX_STOCK:
                return ImportMessages.INVALID_STOCK
        except ValueError:
            return ImportMessages.INVALID_STOCK
        if stock < ImportConfig.MIN_STOCK:
            return ImportMessages.INVALID_STOCK

        return price, stock

    @staticmethod
    def _save_offer_savepoint(
        seller: Seller,
        product: Product,
        price: Decimal,
        stock: int,
        row_num: int,
        item_name: str,
        created_cnt: int,
        updated_cnt: int,
        rejected: list[RejectedRow],
    ) -> tuple[int, int]:
        """Сохраняет предложение внутри savepoint для изоляции ошибок целостности

        Args:
            seller:      объект магазина
            product:     объект товара
            price:       проверенная цена
            stock:       проверенный остаток
            row_num:     номер обрабатываемой строки
            item_name:   название товара для протокола
            created_cnt: текущий счетчик созданных записей
            updated_cnt: текущий счетчик обновленных записей
            rejected:    список отклоненных записей

        Returns:
            обновленные счетчики созданных и обновленных записей
        """
        try:
            with transaction.atomic():
                _, created = ProductOffer.objects.update_or_create(
                    product=product,
                    seller=seller,
                    defaults={'price': price, 'stock_quantity': stock},
                )
            if created:
                return created_cnt + 1, updated_cnt
            return created_cnt, updated_cnt + 1
        except (DataError, IntegrityError):
            rejected.append(RejectedRow(row_num, item_name, ImportMessages.DB_ERROR))
            return created_cnt, updated_cnt

    @staticmethod
    def _fetch_api_items() -> list[dict]:
        """Запрашивает список товаров из внешнего REST API DummyJSON


        Returns:
            список словарей товаров из JSON-ответа

        Raises:
            ValueError: при сетевой ошибке, таймауте или некорректном JSON
        """
        try:
            req = urllib.request.Request(
                ImportConfig.API_URL,
                headers=ImportConfig.API_HEADERS,
            )
            with urllib.request.urlopen(req, timeout=ImportConfig.API_TIMEOUT_SEC) as resp:
                payload = json.loads(resp.read().decode(ImportConfig.JSON_ENCODING))
            return payload.get(ApiJsonKeys.PRODUCTS, [])

        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
            raise ValueError(ImportMessages.API_ERROR.format(error=err)) from err

    @staticmethod
    def _finalize_report(
        total: int,
        created_cnt: int,
        updated_cnt: int,
        rejected: list[RejectedRow],
        strict_mode: bool,
    ) -> ImportReport:
        """Завершает транзакцию с откатом при строгом режиме и формирует отчет

        Args:
            total:       общее число входных записей
            created_cnt: число созданных предложений
            updated_cnt: число обновленных предложений
            rejected:    перечень отклоненных записей
            strict_mode: флаг отката всей транзакции при ошибках

        Returns:
            итоговый объект ImportReport
        """
        if strict_mode and rejected:
            transaction.set_rollback(True)
            return ImportReport(
                total=total,
                created=0,
                updated=0,
                rejected=rejected,
                rolled_back=True,
            )

        return ImportReport(
            total=total,
            created=created_cnt,
            updated=updated_cnt,
            rejected=rejected,
            rolled_back=False,
        )
