"""Содержит перечисления допустимых значений для категориальных полей"""

from django.db import models


class GenderChoices(models.TextChoices):
    """Определяет перечень допустимых кодов пола покупателя"""

    MALE   = 'M', 'Мужской'
    FEMALE = 'F', 'Женский'
    OTHER  = 'O', 'Не указан'


class OrderStatusChoices(models.TextChoices):
    """Определяет жизненный цикл и допустимые статусы заказа"""

    CREATED   = 'CREATED',   'Создан'
    PAID      = 'PAID',      'Оплачен'
    SHIPPED   = 'SHIPPED',   'Отправлен'
    COMPLETED = 'COMPLETED', 'Доставлен'
    CANCELLED = 'CANCELLED', 'Отменен'
