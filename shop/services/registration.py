"""Содержит сервисный слой транзакционной регистрации и создания пользователей"""

from datetime import date

from django.contrib.auth.models import Group, User
from django.db import IntegrityError,DataError, transaction

from shop.constants.auth import RoleNames
from shop.constants.choices import GenderChoices
from shop.constants.registration import AccountMessages
from shop.models import (
    Customer,
    CustomerProfile,
    Seller,
    SellerRequisites,
)


class UserAccountService:
    """Инкапсулирует транзакционное создание пользователей и доменных профилей"""

    @staticmethod
    @transaction.atomic
    def register_customer(
        username: str,
        first_name: str,
        last_name: str,
        email: str,
        password: str,
        phone: str = '',
        birth_date: date | None = None,
        gender: str = GenderChoices.OTHER,
    ) -> User:
        """Регистрирует покупателя, создавая User, Customer и CustomerProfile (1:1)

        Args:
            username:   уникальный логин
            first_name: имя покупателя
            last_name:  фамилия покупателя
            email:      уникальный адрес электронной почты
            password:   пароль в открытом виде для хеширования
            phone:      необязательный номер телефона
            birth_date: необязательная дата рождения
            gender:     код пола из перечисления GenderChoices

        Returns:
            созданный объект User с ролью покупателя

        Raises:
            ValueError: при занятом логине, email или телефоне
        """
        clean_username = username.strip()
        clean_email    = email.strip().lower()
        clean_phone    = phone.strip() or None

        UserAccountService._validate_unique_user_fields(clean_username, clean_email)
        if clean_phone and CustomerProfile.objects.filter(phone=clean_phone).exists():
            raise ValueError(AccountMessages.PHONE_EXISTS)

        try:
            user = User.objects.create_user(
                username=clean_username,
                email=clean_email,
                password=password,
                first_name=first_name.strip(),
                last_name=last_name.strip(),
            )
            group, _ = Group.objects.get_or_create(name=RoleNames.CUSTOMER)
            user.groups.add(group)

            customer = Customer.objects.create(
                user=user,
                first_name=first_name.strip(),
                last_name=last_name.strip(),
                email=clean_email,
            )
            CustomerProfile.objects.create(
                customer=customer,
                phone=clean_phone,
                birth_date=birth_date,
                gender=gender,
            )
            return user
        except (IntegrityError, DataError) as err:
            raise ValueError(AccountMessages.DB_ERROR) from err

    @staticmethod
    @transaction.atomic
    def create_user_by_admin(data: dict) -> User:
        """Создает учетную запись выбранной роли с привязкой доменных сущностей

        Args:
            data: очищенные данные формы AdminUserCreateForm

        Returns:
            созданный объект User

        Raises:
            ValueError: при нарушении уникальности или ограничений БД
        """
        role           = data['role']
        clean_username = data['username'].strip()
        clean_email    = data['email'].strip().lower()
        password       = data['password']

        if role == RoleNames.CUSTOMER:
            return UserAccountService.register_customer(
                username=clean_username,
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=clean_email,
                password=password,
            )

        UserAccountService._validate_unique_user_fields(clean_username, clean_email)


        if role == RoleNames.ADMIN:
            user = User.objects.create_user(
                username=clean_username,
                email=clean_email,
                password=password,
                is_staff=True,
                is_superuser=True,
            )
            group, _ = Group.objects.get_or_create(name=RoleNames.ADMIN)
            user.groups.add(group)
            return user

        shop_name = data['shop_name'].strip()
        inn       = data['inn'].strip()
        if Seller.objects.filter(name__iexact=shop_name).exists():
            raise ValueError(AccountMessages.SHOP_EXISTS)
        if Seller.objects.filter(contact_email__iexact=clean_email).exists():
            raise ValueError(AccountMessages.EMAIL_EXISTS)
        if SellerRequisites.objects.filter(inn=inn).exists():
            raise ValueError(AccountMessages.INN_EXISTS)

        try:
            user = User.objects.create_user(
                username=clean_username,
                email=clean_email,
                password=password,
            )
            group, _ = Group.objects.get_or_create(name=RoleNames.SELLER)
            user.groups.add(group)

            seller = Seller.objects.create(
                user=user,
                name=shop_name,
                contact_email=clean_email,
            )
            SellerRequisites.objects.create(
                seller=seller,
                inn=inn,
                bank_account=data['bank_account'].strip(),
            )
            return user
        except (IntegrityError, DataError) as err:
            raise ValueError(AccountMessages.DB_ERROR) from err

    @staticmethod
    def _validate_unique_user_fields(username: str, email: str) -> None:
        """Проверяет уникальность логина и email среди существующих записей

        Args:
            username: проверяемый логин
            email:    проверяемый email

        Raises:
            ValueError: если логин или email уже заняты
        """
        if User.objects.filter(username__iexact=username).exists():
            raise ValueError(AccountMessages.USERNAME_EXISTS)
        if User.objects.filter(email__iexact=email).exists() or Customer.objects.filter(email__iexact=email).exists():
            raise ValueError(AccountMessages.EMAIL_EXISTS)