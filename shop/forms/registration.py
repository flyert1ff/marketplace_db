"""Содержит формы публичной регистрации покупателя и создания пользователей"""

from django import forms
from django.contrib.auth.password_validation import validate_password

from shop.constants.auth import RoleNames
from shop.constants.choices import GenderChoices
from shop.constants.domain import FieldLengths
from shop.constants.registration import (
    AccountFormFields,
    AccountFormats,
    AccountLabels,
    AccountLimits,
    AccountMessages,
)


class CustomerRegistrationForm(forms.Form):
    """Описывает форму самостоятельной регистрации нового покупателя"""

    username = forms.CharField(
        max_length=FieldLengths.NAME_SHORT,
        label=AccountLabels.USERNAME,
    )
    first_name = forms.CharField(
        max_length=FieldLengths.NAME_SHORT,
        label=AccountLabels.FIRST_NAME,
    )
    last_name = forms.CharField(
        max_length=FieldLengths.NAME_SHORT,
        label=AccountLabels.LAST_NAME,
    )
    email = forms.EmailField(
        label=AccountLabels.EMAIL,
    )
    phone = forms.CharField(
        max_length=FieldLengths.PHONE,
        required=False,
        label=AccountLabels.PHONE,
    )
    birth_date = forms.DateField(
        required=False,
        label=AccountLabels.BIRTH_DATE,
        input_formats=AccountFormats.DATE_INPUT_FORMATS,
        widget=forms.DateInput(attrs={'type': AccountFormats.DATE_INPUT_TYPE}),
    )
    gender = forms.ChoiceField(
        choices=GenderChoices.choices,
        initial=GenderChoices.OTHER,
        label=AccountLabels.GENDER,
    )
    password = forms.CharField(
        label=AccountLabels.PASSWORD,
        widget=forms.PasswordInput,
    )
    password_confirm = forms.CharField(
        label=AccountLabels.PASSWORD_CONFIRM,
        widget=forms.PasswordInput,
    )

    def clean(self) -> dict:
        """Проверяет сложность пароля и совпадение подтверждения пароля

        Returns:
            словарь очищенных данных формы
        """
        cleaned  = super().clean()
        password = cleaned.get(AccountFormFields.PASSWORD)
        confirm  = cleaned.get(AccountFormFields.PASSWORD_CONFIRM)

        if password:
            validate_password(password)
        if password and confirm and password != confirm:
            self.add_error(AccountFormFields.PASSWORD_CONFIRM, AccountMessages.PASSWORDS_MISMATCH)
        return cleaned


class AdminUserCreateForm(forms.Form):
    """Описывает форму создания пользователя любой роли администратором"""

    role = forms.ChoiceField(
        choices=[(r, r) for r in RoleNames.ALL],
        label=AccountLabels.ROLE,
    )
    username = forms.CharField(
        max_length=FieldLengths.NAME_SHORT,
        label=AccountLabels.USERNAME,
    )
    email = forms.EmailField(
        label=AccountLabels.EMAIL,
    )
    password = forms.CharField(
        label=AccountLabels.PASSWORD,
        widget=forms.PasswordInput,
    )
    first_name = forms.CharField(
        max_length=FieldLengths.NAME_SHORT,
        required=False,
        label=AccountLabels.FIRST_NAME,
    )
    last_name = forms.CharField(
        max_length=FieldLengths.NAME_SHORT,
        required=False,
        label=AccountLabels.LAST_NAME,
    )
    shop_name = forms.CharField(
        max_length=FieldLengths.NAME_MEDIUM,
        required=False,
        label=AccountLabels.SHOP_NAME,
    )
    inn = forms.CharField(
        max_length=FieldLengths.INN,
        required=False,
        label=AccountLabels.INN,
    )
    bank_account = forms.CharField(
        max_length=FieldLengths.BANK_ACCOUNT,
        required=False,
        label=AccountLabels.BANK_ACCOUNT,
    )

    def clean(self) -> dict:
        """Проверяет пароль и обязательность полей в зависимости от выбранной роли

        Returns:
            словарь очищенных данных формы
        """
        cleaned  = super().clean()
        role     = cleaned.get(AccountFormFields.ROLE)
        password = cleaned.get(AccountFormFields.PASSWORD)

        if password:
            validate_password(password)


        if role == RoleNames.CUSTOMER:
            if not cleaned.get(AccountFormFields.FIRST_NAME) or not cleaned.get(AccountFormFields.LAST_NAME):
                raise forms.ValidationError(AccountMessages.CUSTOMER_FIELDS_REQ)

        if role == RoleNames.SELLER:
            shop = (cleaned.get(AccountFormFields.SHOP_NAME) or '').strip()
            inn  = (cleaned.get(AccountFormFields.INN) or '').strip()
            acc  = (cleaned.get(AccountFormFields.BANK_ACCOUNT) or '').strip()

            if not all((shop, inn, acc)):
                raise forms.ValidationError(AccountMessages.SELLER_FIELDS_REQ)
            if not inn.isdigit() or not (AccountLimits.INN_MIN_LENGTH <= len(inn) <= FieldLengths.INN):
                self.add_error(AccountFormFields.INN, AccountMessages.INN_BAD_FORMAT)
            if not acc.isdigit() or len(acc) != AccountLimits.BANK_ACCOUNT_MIN_LENGTH:
                self.add_error(AccountFormFields.BANK_ACCOUNT, AccountMessages.ACCOUNT_BAD_FORMAT)

        return cleaned