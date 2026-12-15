"""Содержит константы регистрации покупателей и создания пользователей"""


class AccountFormFields:
    """Определяет имена полей форм регистрации и создания учетной записи"""

    USERNAME         = 'username'
    EMAIL            = 'email'
    PASSWORD         = 'password'
    PASSWORD_CONFIRM = 'password_confirm'
    ROLE             = 'role'
    FIRST_NAME       = 'first_name'
    LAST_NAME        = 'last_name'
    PHONE            = 'phone'
    BIRTH_DATE       = 'birth_date'
    GENDER           = 'gender'
    SHOP_NAME        = 'shop_name'
    INN              = 'inn'
    BANK_ACCOUNT     = 'bank_account'


class AccountLabels:
    """Определяет русскоязычные подписи полей и заголовки форм"""

    USERNAME           = 'Логин'
    EMAIL              = 'Email'
    PASSWORD           = 'Пароль'
    PASSWORD_CONFIRM   = 'Подтверждение пароля'
    ROLE               = 'Роль в системе'
    FIRST_NAME         = 'Имя'
    LAST_NAME          = 'Фамилия'
    PHONE              = 'Телефон'
    BIRTH_DATE         = 'Дата рождения'
    GENDER             = 'Пол'
    SHOP_NAME          = 'Название магазина'
    INN                = 'ИНН (10–12 цифр)'
    BANK_ACCOUNT       = 'Расчетный счет (20 цифр)'
    TITLE_REGISTER     = 'Регистрация покупателя'
    TITLE_ADMIN_CREATE = 'Создать пользователя'


class AccountFormats:
    """Определяет HTML-типы и форматы ввода дат"""

    DATE_INPUT_TYPE    = 'date'
    DATE_INPUT_FORMATS = ('%Y-%m-%d', '%d.%m.%Y')


class AccountLimits:
    """Определяет ограничения длины и валидации полей учетных записей"""

    INN_MIN_LENGTH          = 10
    BANK_ACCOUNT_MIN_LENGTH = 20


class AccountMessages:
    """Определяет сообщения валидации и результаты создания учетных записей"""

    PASSWORDS_MISMATCH  = 'Введенные пароли не совпадают'
    USERNAME_EXISTS     = 'Пользователь с таким логином уже существует'
    EMAIL_EXISTS        = 'Указанный email уже зарегистрирован в системе'
    PHONE_EXISTS        = 'Указанный номер телефона уже привязан к другому профилю'
    SHOP_EXISTS         = 'Магазин с таким названием уже зарегистрирован'
    INN_EXISTS          = 'Продавец с таким ИНН уже зарегистрирован'
    CUSTOMER_FIELDS_REQ = 'Для роли Покупатель необходимо заполнить имя и фамилию'
    SELLER_FIELDS_REQ   = 'Для роли Продавец укажите название магазина, ИНН и расчетный счет'
    INN_BAD_FORMAT      = 'ИНН должен содержать от 10 до 12 цифр'
    ACCOUNT_BAD_FORMAT  = 'Расчетный счет должен содержать ровно 20 цифр'
    REGISTER_SUCCESS    = 'Регистрация прошла успешно! Теперь войдите под своим логином'
    USER_CREATED        = 'Учетная запись {username} ({role}) успешно создана'
    DB_ERROR            = 'Операция отклонена базой данных из-за нарушения ограничений целостности'