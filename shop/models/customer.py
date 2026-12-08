"""Содержит доменные модели покупателей и их профилей"""

from django.db import models
from django.db.models import Q
from django.conf import settings

from shop.constants.choices import GenderChoices
from shop.constants.domain import FieldLengths
from shop.constants.labels import DisplayTemplates, PluralNames, VerboseNames
from shop.constants.schema import ConstraintNames, RelatedNames, TableNames


class Customer(models.Model):
    """Представляет учетную сущность покупателя

    Attributes:
        first_name:    имя покупателя
        last_name:     фамилия покупателя
        email:         уникальный адрес электронной почты покупателя
        user:          необязательная ссылка на учетную запись входа
    """

    first_name = models.CharField(
        max_length=FieldLengths.NAME_SHORT,
        verbose_name=VerboseNames.FIRST_NAME,
    )
    last_name = models.CharField(
        max_length=FieldLengths.NAME_SHORT,
        verbose_name=VerboseNames.LAST_NAME,
    )
    email = models.EmailField(
        unique=True,
        verbose_name=VerboseNames.EMAIL,
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name=RelatedNames.CUSTOMER_ACCOUNT,
        verbose_name=VerboseNames.USER_ACCOUNT
    )

    class Meta:
        """Определяет параметры таблицы покупателей в базе данных"""

        db_table = TableNames.CUSTOMER
        verbose_name = VerboseNames.CUSTOMER
        verbose_name_plural = PluralNames.CUSTOMERS

    def __str__(self) -> str:
        """Возвращает форматированное полное имя покупателя

        Returns:
            Строка с фамилией и именем покупателя
        """
        return DisplayTemplates.CUSTOMER_FULL_NAME.format(
            last_name=self.last_name,
            first_name=self.first_name,
        )


class CustomerProfile(models.Model):
    """Представляет расширенный профиль покупателя

    Attributes:
        customer: ссылка на покупателя, выступающая первичным ключом
        phone: уникальный контактный номер телефона
        birth_date: дата рождения покупателя
        gender: код пола из перечисления GenderChoices
    """

    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name=RelatedNames.PROFILE,
        verbose_name=VerboseNames.CUSTOMER,
    )
    phone = models.CharField(
        max_length=FieldLengths.PHONE,
        unique=True,
        null=True,
        blank=True,
        verbose_name=VerboseNames.PHONE,
    )
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=VerboseNames.BIRTH_DATE,
    )
    gender = models.CharField(
        max_length=FieldLengths.GENDER,
        choices=GenderChoices.choices,
        default=GenderChoices.OTHER,
        verbose_name=VerboseNames.GENDER,
    )

    class Meta:
        """Определяет параметры таблицы и ограничения профиля покупателя"""

        db_table = TableNames.CUSTOMER_PROFILE
        verbose_name = VerboseNames.CUSTOMER_PROFILE
        verbose_name_plural = PluralNames.CUSTOMER_PROFILES
        constraints = [
            models.CheckConstraint(
                condition=Q(gender__in=GenderChoices.values),
                name=ConstraintNames.CHK_PROFILE_GENDER,
            ),
        ]

    def __str__(self) -> str:
        """Возвращает строковое представление профиля покупателя

        Returns:
            Отформатированная строка профиля с именем покупателя
        """
        return DisplayTemplates.CUSTOMER_PROFILE.format(customer=self.customer)
