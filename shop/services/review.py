"""Содержит сервисный слой создания и обновления отзывов покупателей"""

from django.contrib.auth.models import AbstractBaseUser
from django.db import DataError, IntegrityError, transaction

from shop.constants.review import ReviewMessages
from shop.models import Customer, Product, Review


class ReviewService:
    """Инкапсулирует операции публикации отзывов с защитой от дублирования"""

    @staticmethod
    @transaction.atomic
    def save_review(user: AbstractBaseUser, product_id: int, rating: int, comment: str) -> Review:
        """Создает или обновляет отзыв покупателя на указанный товар

        Args:
            user:       аутентифицированный покупатель
            product_id: идентификатор оцениваемого товара
            rating:     оценка от 1 до 5
            comment:    текст отзыва

        Returns:
            созданный или обновленный объект Review

        Raises:
            ValueError: если профиль покупателя или товар не найдены, либо нарушены ограничения БД
        """
        customer = Customer.objects.filter(user=user).first()
        if customer is None:
            raise ValueError(ReviewMessages.CUSTOMER_REQUIRED)

        product = Product.objects.filter(pk=product_id).first()
        if product is None:
            raise ValueError(ReviewMessages.PRODUCT_NOT_FOUND)

        try:
            review, _ = Review.objects.update_or_create(
                customer=customer,
                product=product,
                defaults={'rating': rating, 'comment': comment.strip()},
            )
            return review
        except (IntegrityError, DataError) as err:
            raise ValueError(ReviewMessages.DB_ERROR) from err