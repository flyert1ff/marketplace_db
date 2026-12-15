"""Содержит константы конфигурации, валидации и сообщений импорта данных"""

from decimal import Decimal


class ImportConfig:
    """Определяет технические параметры обработки CSV и внешнего API"""

    MAX_FILE_SIZE_BYTES    = 2 * 1024 * 1024
    ALLOWED_EXTENSION      = '.csv'
    JSON_ENCODING          = 'utf-8'
    ENCODING               = 'utf-8'
    API_HEADERS            = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
        'Accept':     'application/json',
    }
    CSV_DELIMITER          = ','
    CONTENT_TYPE_CSV       = 'text/csv; charset=utf-8'
    CONTENT_DISPOSITION    = 'Content-Disposition'
    ATTACHMENT_HEADER      = 'attachment; filename="{filename}"'
    SAMPLE_FILENAME        = 'sample_offers_import.csv'
    API_URL                = 'https://dummyjson.com/products?limit=10'
    API_TIMEOUT_SEC        = 5
    SAMPLE_VALID_COUNT     = 3
    MIN_PRICE_EXCLUSIVE    = Decimal('0.00')
    MIN_STOCK              = 0
    FIRST_DATA_ROW_NUM     = 2
    DANGEROUS_CSV_PREFIXES = ('=', '+', '-', '@', '\t', '\r')


class ImportColumns:
    """Определяет ожидаемые имена колонок входного CSV-файла"""

    PRODUCT_NAME   = 'product_name'
    PRICE          = 'price'
    STOCK_QUANTITY = 'stock_quantity'
    REQUIRED       = (PRODUCT_NAME, PRICE, STOCK_QUANTITY)


class ApiJsonKeys:
    """Определяет ключи JSON-ответа внешнего API DummyJSON"""

    PRODUCTS    = 'products'
    TITLE       = 'title'
    DESCRIPTION = 'description'
    PRICE       = 'price'
    STOCK       = 'stock'


class ImportParams:
    """Определяет имена полей HTML-форм импорта"""

    SOURCE_TYPE = 'source_type'
    SOURCE_CSV  = 'csv'
    SOURCE_API  = 'api'
    CSV_FILE    = 'csv_file'
    STRICT_MODE = 'strict_mode'
    CATEGORY_ID = 'category_id'
    CHECKBOX_ON = 'on'


class ImportSampleData:
    """Определяет тестовые значения для генерации демонстрационного CSV"""

    VALID_PRICE = '1990.00'
    VALID_STOCK = '15'
    BAD_PRODUCT = 'Несуществующий товар XYZ'
    BAD_PRICE   = '-500.00'
    BAD_STOCK   = 'не_число'


class ImportMessages:
    """Определяет сообщения валидации и протокола импорта"""

    NO_FILE            = 'Файл для загрузки не выбран'
    BAD_EXTENSION      = 'Поддерживается загрузка только файлов с расширением .csv'
    FILE_TOO_LARGE     = 'Размер файла превышает допустимый предел в 2 МБ'
    BAD_ENCODING       = 'Ошибка декодирования файла: ожидается кодировка UTF-8'
    BAD_HEADERS        = 'Неверная структура CSV: требуются колонки product_name, price, stock_quantity'
    EMPTY_NAME         = 'Пустое наименование товара'
    CSV_INJECTION      = 'Обнаружен запрещенный спецсимвол в начале строки'
    PRODUCT_NOT_FOUND  = 'Товар не найден в справочнике каталога'
    INVALID_PRICE      = 'Цена должна быть корректным числом больше нуля'
    INVALID_STOCK      = 'Остаток должен быть целым неотрицательным числом'
    DB_ERROR           = 'Нарушение ограничений целостности базы данных'
    CATEGORY_NOT_FOUND = 'Выбранная категория не найдена в справочнике'
    API_ERROR          = 'Не удалось получить данные от внешнего API: {error}'
    ROLLBACK_NOTICE    = 'Включен строгий режим: из-за ошибок вся транзакция полностью отменена'
    IMPORT_DONE        = 'Обработано строк: {total}, создано: {created}, обновлено: {updated}, отклонено: {rejected}'