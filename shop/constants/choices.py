"""Содержит перечисления допустимых значений для полей с категориями"""

from django.db import models


class GenderChoices(models.TextChoices):
    """Определяет перечень полов покупателя"""

    MALE   = 'M', 'Мужской'
    FEMALE = 'F', 'Женский'
    OTHER  = 'O', 'Не указан'