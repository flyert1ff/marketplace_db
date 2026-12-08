"""Содержит сервисный слой управления ролями, блокировкой и доступом пользователей"""

import os

from django.contrib.auth.models import AbstractBaseUser, Group, User
from django.core.exceptions import PermissionDenied
from django.db import transaction

from shop.constants.auth import (
    AuthFields,
    AuthMessages,
    DemoUserConfigs,
    RoleNames,
)
from shop.models import Customer, Seller


class AuthService:
    """Инкапсулирует операции ролевой модели и управления учетными записями"""

    @staticmethod
    def get_user_role(user: AbstractBaseUser) -> str | None:
        """Определяет основную роль аутентифицированного пользователя

        Args:
            user: проверяемый объект пользователя

        Returns:
            наименование роли или None для анонимного пользователя
        """
        if not user.is_authenticated:
            return None
        if user.is_superuser:
            return RoleNames.ADMIN

        group = user.groups.filter(name__in=RoleNames.ALL).first()
        return group.name if group else None

    @staticmethod
    def has_role(user: AbstractBaseUser, role_name: str) -> bool:
        """Проверяет принадлежность пользователя к указанной роли

        Args:
            user:      объект пользователя
            role_name: требуемое наименование роли

        Returns:
            истина, если пользователь обладает указанной ролью
        """
        if not user.is_authenticated:
            return False
        if user.is_superuser and role_name == RoleNames.ADMIN:
            return True
        return user.groups.filter(**{AuthFields.NAME: role_name}).exists()

    @staticmethod
    @transaction.atomic
    def toggle_user_active(admin_user: AbstractBaseUser, target_user_id: int) -> bool:
        """Переключает статус блокировки учетной записи администратором

        Args:
            admin_user:     инициатор операции с правами администратора
            target_user_id: идентификатор целевого пользователя

        Returns:
            новое значение флага активности учетной записи

        Raises:
            PermissionDenied: при попытке заблокировать самого себя
            ValueError:       если целевой пользователь не найден
        """
        if admin_user.pk == target_user_id:
            raise PermissionDenied(AuthMessages.CANNOT_BLOCK_SELF)

        target = User.objects.filter(pk=target_user_id).first()
        if target is None:
            raise ValueError(AuthMessages.USER_NOT_FOUND)

        target.is_active = not target.is_active
        target.save(update_fields=[AuthFields.IS_ACTIVE])
        return target.is_active

    @staticmethod
    @transaction.atomic
    def setup_roles_and_demo_users() -> None:
        """Инициализирует группы ролей и тестовые аккаунты для всех трех ролей

        Raises:
            ValueError: если в переменных окружения не задан демо-пароль
        """
        demo_password = os.environ.get(DemoUserConfigs.ENV_PASSWORD)
        if not demo_password:
            raise ValueError(AuthMessages.MISSING_DEMO_PASS)

        groups = {
            name: Group.objects.get_or_create(name=name)[0]
            for name in RoleNames.ALL
        }

        AuthService._ensure_admin_demo(demo_password, groups[RoleNames.ADMIN])
        AuthService._ensure_seller_demo(demo_password, groups[RoleNames.SELLER])
        AuthService._ensure_customer_demo(demo_password, groups[RoleNames.CUSTOMER])

    @staticmethod
    def _ensure_admin_demo(password: str, group: Group) -> None:
        """Создает или обновляет демонстрационную учетную запись администратора


        Args:
            password: исходный пароль до хеширования
            group:    объект группы роли администратора
        """
        admin_user, created = User.objects.get_or_create(
            username=DemoUserConfigs.ADMIN_USERNAME,
            defaults={
                'email':        DemoUserConfigs.ADMIN_EMAIL,
                'is_staff':     True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password(password)
            admin_user.save()
        admin_user.groups.add(group)

    @staticmethod
    def _ensure_seller_demo(password: str, group: Group) -> None:
        """Создает демонстрационную учетную запись продавца и связывает с Seller

        Args:
            password: исходный пароль до хеширования
            group:    объект группы роли продавца
        """
        seller_user, created = User.objects.get_or_create(
            username=DemoUserConfigs.SELLER_USERNAME,
            defaults={'email': DemoUserConfigs.SELLER_EMAIL},
        )
        if created:
            seller_user.set_password(password)
            seller_user.save()
        seller_user.groups.add(group)

        if not Seller.objects.filter(user=seller_user).exists():
            free_seller = Seller.objects.filter(user__isnull=True).first()
            if free_seller:
                free_seller.user = seller_user
                free_seller.save(update_fields=['user'])

    @staticmethod
    def _ensure_customer_demo(password: str, group: Group) -> None:
        """Создает демонстрационную учетную запись покупателя и связывает с Customer

        Args:
            password: исходный пароль до хеширования
            group:    объект группы роли покупателя
        """
        customer_user, created = User.objects.get_or_create(
            username=DemoUserConfigs.CUSTOMER_USERNAME,
            defaults={'email': DemoUserConfigs.CUSTOMER_EMAIL},
        )
        if created:
            customer_user.set_password(password)
            customer_user.save()
        customer_user.groups.add(group)

        if not Customer.objects.filter(user=customer_user).exists():
            free_customer = Customer.objects.filter(user__isnull=True).first()
            if free_customer:
                free_customer.user = customer_user
                free_customer.save(update_fields=['user'])