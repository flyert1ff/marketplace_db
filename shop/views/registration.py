"""Содержит представления регистрации покупателей и создания пользователей"""

from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from shop.constants.auth import RoleNames
from shop.constants.registration import (
    AccountFormFields,
    AccountLabels,
    AccountMessages,
)
from shop.constants.web import ContextKeys, RouteNames, TemplatePaths
from shop.decorators import role_required
from shop.forms.registration import AdminUserCreateForm, CustomerRegistrationForm
from shop.services.registration import UserAccountService


def register_customer_view(request: HttpRequest) -> HttpResponse:
    """Отображает форму регистрации и создает нового покупателя

    Args:
        request: входящий HTTP-запрос

    Returns:
        страница регистрации или редирект на страницу входа
    """
    if request.user.is_authenticated:
        return redirect(RouteNames.HOME)

    form = CustomerRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            UserAccountService.register_customer(
                username=form.cleaned_data[AccountFormFields.USERNAME],
                first_name=form.cleaned_data[AccountFormFields.FIRST_NAME],
                last_name=form.cleaned_data[AccountFormFields.LAST_NAME],
                email=form.cleaned_data[AccountFormFields.EMAIL],
                password=form.cleaned_data[AccountFormFields.PASSWORD],
                phone=form.cleaned_data[AccountFormFields.PHONE],
                birth_date=form.cleaned_data[AccountFormFields.BIRTH_DATE],
                gender=form.cleaned_data[AccountFormFields.GENDER],
            )
            messages.success(request, AccountMessages.REGISTER_SUCCESS)
            return redirect(RouteNames.LOGIN)
        except ValueError as err:
            messages.error(request, str(err))

    context = {
        ContextKeys.FORM:       form,
        ContextKeys.PAGE_TITLE: AccountLabels.TITLE_REGISTER,
    }
    return render(request, TemplatePaths.REGISTER, context)


@role_required(RoleNames.ADMIN)
def admin_user_create_view(request: HttpRequest) -> HttpResponse:
    """Отображает форму и создает нового пользователя выбранной роли

    Args:
        request: входящий HTTP-запрос

    Returns:
        страница создания учетной записи или редирект на список пользователей
    """
    form = AdminUserCreateForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            user = UserAccountService.create_user_by_admin(form.cleaned_data)
            role = form.cleaned_data[AccountFormFields.ROLE]
            messages.success(
                request,
                AccountMessages.USER_CREATED.format(username=user.username, role=role),
            )
            return redirect(RouteNames.USER_LIST)
        except ValueError as err:
            messages.error(request, str(err))

    context = {
        ContextKeys.FORM:       form,
        ContextKeys.PAGE_TITLE: AccountLabels.TITLE_ADMIN_CREATE,
    }
    return render(request, TemplatePaths.USER_CREATE, context)