"""Содержит константы SQL-запросов, параметров и экспорта аналитических отчетов"""

from shop.constants.auth import RoleNames


class ReportKeys:
    """Определяет идентификаторы доступных аналитических отчетов"""

    REVENUE_BY_CATEGORY = 'revenue_by_category'
    TOP_SELLERS         = 'top_sellers'
    LOW_STOCK           = 'low_stock'
    PROMOCODES          = 'promocodes'
    CUSTOMER_ACTIVITY   = 'customer_activity'


class ReportParams:
    """Определяет имена GET-параметров формы фильтрации отчетов"""

    REPORT    = 'report'
    DATE_FROM = 'date_from'
    DATE_TO   = 'date_to'
    THRESHOLD = 'threshold'
    EXPORT    = 'export'


class ExportFormats:
    """Определяет поддерживаемые форматы выгрузки результатов отчетов"""

    HTML = 'html'
    CSV  = 'csv'
    PDF  = 'pdf'


class ReportDefaults:
    """Определяет значения по умолчанию для параметров аналитических отчетов"""

    DAYS_BACK        = 180
    THRESHOLD_ZERO   = 0
    LOW_STOCK_LIMIT  = 25
    DATE_FORMAT      = '%Y-%m-%d'
    DATETIME_DISPLAY = '%d.%m.%Y %H:%M:%S'


class ReportSqlQueries:
    """Определяет параметризованные нативные SQL-запросы (подготовленные выражения)"""

    REVENUE_BY_CATEGORY = """
        SELECT
            c.name                                         AS category_name,
            COUNT(DISTINCT o.id)                           AS orders_count,
            COALESCE(SUM(oi.quantity), 0)                  AS items_sold,
            ROUND(SUM(oi.quantity * oi.price_at_purchase), 2) AS gross_revenue
        FROM category c
        JOIN product p        ON p.category_id = c.id
        JOIN product_offer po ON po.product_id = p.id
        JOIN order_item oi    ON oi.offer_id   = po.id
        JOIN order_info o     ON o.id          = oi.order_id
        WHERE o.order_date >= %s::date
          AND o.order_date < (%s::date + INTERVAL '1 day')
          AND o.status != 'CANCELLED'
        GROUP BY c.id, c.name
        HAVING SUM(oi.quantity * oi.price_at_purchase) >= %s
        ORDER BY gross_revenue DESC
    """

    TOP_SELLERS = """
        SELECT
            s.name                                         AS seller_name,
            s.rating                                       AS seller_rating,
            COUNT(DISTINCT o.id)                           AS orders_count,
            COALESCE(SUM(oi.quantity), 0)                  AS items_sold,
            ROUND(SUM(oi.quantity * oi.price_at_purchase), 2) AS total_revenue
        FROM seller s
        JOIN product_offer po ON po.seller_id = s.id
        JOIN order_item oi    ON oi.offer_id  = po.id
        JOIN order_info o     ON o.id         = oi.order_id
        WHERE o.order_date >= %s::date
          AND o.order_date < (%s::date + INTERVAL '1 day')
          AND o.status != 'CANCELLED'
        GROUP BY s.id, s.name, s.rating
        HAVING COUNT(DISTINCT o.id) >= %s
        ORDER BY total_revenue DESC
    """

    LOW_STOCK = """
        SELECT
            p.name                        AS product_name,
            c.name                        AS category_name,
            s.name                        AS seller_name,
            po.price                      AS current_price,
            po.stock_quantity             AS stock_left,
            COALESCE(SUM(oi.quantity), 0) AS total_sold
        FROM product_offer po
        JOIN product p        ON p.id          = po.product_id
        JOIN category c       ON c.id          = p.category_id
        JOIN seller s         ON s.id          = po.seller_id
        LEFT JOIN order_item oi ON oi.offer_id = po.id
        WHERE po.stock_quantity <= %s
          AND (%s::int IS NULL OR s.user_id = %s::int)
        GROUP BY po.id, p.name, c.name, s.name, po.price, po.stock_quantity
        ORDER BY po.stock_quantity ASC, total_sold DESC
    """


    PROMOCODES = """
        SELECT
            pr.code                            AS promo_code,
            pr.discount_percent                AS discount_pct,
            COUNT(o.id)                        AS orders_count,
            COUNT(DISTINCT c.id)               AS unique_customers,
            ROUND(COALESCE(SUM(o.total_amount), 0), 2) AS total_turnover,
            ROUND(COALESCE(AVG(o.total_amount), 0), 2) AS avg_check
        FROM promocode pr
        JOIN order_info o ON o.promocode_id = pr.id
        JOIN customer c   ON c.id           = o.customer_id
        WHERE o.order_date >= %s::date
          AND o.order_date < (%s::date + INTERVAL '1 day')
        GROUP BY pr.id, pr.code, pr.discount_percent
        HAVING COUNT(o.id) >= %s
        ORDER BY orders_count DESC
    """

    CUSTOMER_ACTIVITY = """
        SELECT
            c.last_name || ' ' || c.first_name         AS full_name,
            c.email                                    AS email,
            COALESCE(cp.gender, 'O')                   AS gender,
            COUNT(o.id)                                AS orders_count,
            ROUND(COALESCE(SUM(o.total_amount), 0), 2) AS total_spent,
            COALESCE(MAX(rev.rev_cnt), 0)              AS reviews_count,
            COALESCE(MAX(rev.avg_rat), 0)              AS avg_rating
        FROM customer c
        LEFT JOIN customer_profile cp ON cp.customer_id = c.id
        JOIN order_info o             ON o.customer_id  = c.id
        LEFT JOIN (
            SELECT customer_id, COUNT(*) AS rev_cnt, ROUND(AVG(rating), 2) AS avg_rat
            FROM review
            GROUP BY customer_id
        ) rev ON rev.customer_id = c.id
        WHERE o.order_date >= %s::date
          AND o.order_date < (%s::date + INTERVAL '1 day')
        GROUP BY c.id, c.last_name, c.first_name, c.email, cp.gender
        HAVING COUNT(o.id) >= %s
        ORDER BY total_spent DESC
    """


class ReportCatalog:
    """Определяет метаданные отчетов: названия, колонки, права ролей и подписи порога"""

    DEFINITIONS = {
        ReportKeys.REVENUE_BY_CATEGORY: {
            'title':           'Выручка и продажи по категориям',
            'roles':           (RoleNames.ADMIN, RoleNames.SELLER),
            'uses_dates':      True,
            'threshold_label': 'Мин. выручка (руб.)',
            'columns':         ('Категория', 'Заказов', 'Продано (шт)', 'Выручка (руб.)'),
        },
        ReportKeys.TOP_SELLERS: {
            'title':           'Рейтинг продавцов по объему продаж',
            'roles':           (RoleNames.ADMIN, RoleNames.SELLER),
            'uses_dates':      True,
            'threshold_label': 'Мин. число заказов',
            'columns':         ('Продавец', 'Рейтинг', 'Заказов', 'Товаров (шт)', 'Выручка (руб.)'),
        },
        ReportKeys.LOW_STOCK: {
            'title':           'Предложения с критическим остатком',
            'roles':           (RoleNames.ADMIN, RoleNames.SELLER),
            'uses_dates':      False,
            'threshold_label': 'Остаток не более (шт)',
            'columns':         ('Товар', 'Категория', 'Продавец', 'Цена (руб.)', 'Остаток', 'Всего продано'),
        },
        ReportKeys.PROMOCODES: {
            'title':           'Эффективность применения промокодов',
            'roles':           (RoleNames.ADMIN,),
            'uses_dates':      True,
            'threshold_label': 'Мин. использований',
            'columns':         ('Промокод', 'Скидка (%)', 'Заказов', 'Покупателей', 'Оборот (руб.)', 'Средний чек (руб.)'),
        },
        ReportKeys.CUSTOMER_ACTIVITY: {
            'title':           'Активность покупателей и отзывы',
            'roles':           (RoleNames.ADMIN,),
            'uses_dates':      True,
            'threshold_label': 'Мин. число заказов',
            'columns':         ('Покупатель', 'Email', 'Пол', 'Заказов', 'Сумма трат (руб.)', 'Отзывов', 'Ср. оценка'),
        },
    }


class ExportConfig:
    """Определяет параметры генерации файлов экспорта CSV и PDF"""


    CSV_ENCODING          = 'utf-8-sig'
    CSV_CONTENT_TYPE      = 'text/csv; charset=utf-8'
    PDF_CONTENT_TYPE      = 'application/pdf'
    CONTENT_DISPOSITION   = 'Content-Disposition'
    ATTACHMENT_TEMPLATE   = 'attachment; filename="{report_key}.{ext}"'
    FONT_REL_PATH         = ('shop', 'assets', 'fonts', 'cyrillic.ttf')
    FONT_NAME             = 'CyrillicFont'
    PDF_FONT_SIZE_TITLE   = 14
    PDF_FONT_SIZE_META    = 9
    PDF_FONT_SIZE_TABLE   = 8
    PDF_HEADER_BG         = '#212529'
    PDF_HEADER_FG         = '#FFFFFF'
    PDF_GRID_COLOR        = '#DEE2E6'
    PDF_ROW_ALT_BG        = '#F8F9FA'
    PDF_MARGIN            = 24
    META_LABEL_TITLE      = 'Наименование отчета'
    META_LABEL_PARAMS     = 'Параметры фильтрации'
    META_LABEL_CREATED_AT = 'Дата и время формирования'
    META_LABEL_USER       = 'Сформировал пользователь'
    PARAMS_PERIOD_FMT     = 'период: {date_from} — {date_to}, порог >= {threshold}'
    PARAMS_STOCK_FMT      = 'порог остатка <= {threshold} шт'
    USER_DISPLAY_FMT      = '{username} ({role})'


class ReportMessages:
    """Определяет сообщения об ошибках параметров и прав доступа к отчетам"""

    UNKNOWN_REPORT     = 'Выбран неизвестный тип отчета'
    INVALID_DATE       = 'Укажите корректные даты периода в формате ГГГГ-ММ-ДД'
    INVALID_DATE_RANGE = 'Дата начала периода не может быть больше даты окончания'
    INVALID_THRESHOLD  = 'Пороговое значение должно быть целым неотрицательным числом'
    ACCESS_DENIED      = 'У вашей роли нет прав для просмотра выбранного отчета'
    FONT_MISSING       = 'Не найден файл кириллического шрифта shop/assets/fonts/cyrillic.ttf'
