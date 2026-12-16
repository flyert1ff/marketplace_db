"""Содержит числовые константы, размеры полей и границы доменной валидации"""

from decimal import Decimal


class FieldLengths:
    """Определяет максимальные длины строковых полей моделей

    Attributes:
        GENDER:       длина кода пола
        INN:          максимальная длина ИНН
        BANK_ACCOUNT: длина номера расчетного счета
        PHONE:        максимальная длина номера телефона
        STATUS:       максимальная длина кода статуса заказа
        PROMOCODE:    максимальная длина кода промокода
        NAME_SHORT:   длина коротких имен (имя, фамилия)
        NAME_MEDIUM:  длина средних наименований (категория, продавец)
        NAME_LONG:    длина полных наименований (товар)
        BACKUP_ENUM:  длина отката
    """

    GENDER       = 1
    INN          = 12
    BANK_ACCOUNT = 20
    PHONE        = 20
    STATUS       = 20
    PROMOCODE    = 50
    NAME_SHORT   = 100
    NAME_MEDIUM  = 150
    NAME_LONG    = 255
    BACKUP_ENUM  = 20

class DecimalConfig:
    """Определяет параметры точности десятичных чисел (Decimal)

    Attributes:
        PRICE_MAX_DIGITS:  общее число знаков для цены товара
        TOTAL_MAX_DIGITS:  общее число знаков для итоговой суммы заказа
        RATING_MAX_DIGITS: общее число знаков для рейтинга продавца
        DECIMAL_PLACES:    число знаков после запятой
    """

    PRICE_MAX_DIGITS  = 10
    TOTAL_MAX_DIGITS  = 12
    RATING_MAX_DIGITS = 3
    DECIMAL_PLACES    = 2


class DefaultValues:
    """Определяет значения по умолчанию для полей базы данных

    Attributes:
        EMPTY_STRING: пустая строка
        DECIMAL_ZERO: нулевое десятичное значение
        ZERO_INT:     нулевое целочисленное значение
    """

    EMPTY_STRING = ''
    DECIMAL_ZERO = Decimal('0.00')
    ZERO_INT     = 0


class DomainBounds:
    """Определяет допустимые числовые границы для ограничений CHECK

    Attributes:
        SELLER_RATING_MIN:      минимальный рейтинг продавца
        SELLER_RATING_MAX:      максимальный рейтинг продавца
        REVIEW_RATING_MIN:      минимальная оценка в отзыве
        REVIEW_RATING_MAX:      максимальная оценка в отзыве
        DISCOUNT_MIN:           минимальный процент скидки по промокоду
        DISCOUNT_MAX:           максимальный процент скидки по промокоду
        PRICE_MIN_EXCLUSIVE:    нижняя исключающая граница цены
        STOCK_MIN:              минимально допустимый остаток товара
        QUANTITY_MIN_EXCLUSIVE: нижняя исключающая граница количества в позиции
        TOTAL_AMOUNT_MIN:       минимально допустимая сумма заказа
        USED_COUNT_MIN:         минимальный счетчик использований
        FILE_SIZE_MIN:          минимальный размер файла
        MAX_PRICE:              максимальная цена
        MAX_STOCK               максимальное количество товара на складе
        MAX_ORDER_QTY           максимальное количество товара в одном заказе

    """

    SELLER_RATING_MIN      = Decimal('0.00')
    SELLER_RATING_MAX      = Decimal('5.00')
    REVIEW_RATING_MIN      = 1
    REVIEW_RATING_MAX      = 5
    DISCOUNT_MIN           = 1
    DISCOUNT_MAX           = 100
    PRICE_MIN_EXCLUSIVE    = Decimal('0.00')
    STOCK_MIN              = 0
    QUANTITY_MIN_EXCLUSIVE = 0
    TOTAL_AMOUNT_MIN       = Decimal('0.00')
    USED_COUNT_MIN         = 0
    FILE_SIZE_MIN          = 0
    MAX_PRICE              = Decimal('99999999.99')
    MAX_STOCK              = 1000000
    MAX_ORDER_QTY          = 1000
