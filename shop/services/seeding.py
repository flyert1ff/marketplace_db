"""Содержит сервис наполнения базы данных реалистичными тестовыми записями"""

import random
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from faker import Faker

from shop.constants.choices import GenderChoices, OrderStatusChoices
from shop.constants.domain import DefaultValues, DomainBounds
from shop.constants.seeding import (
    SeedBounds,
    SeedCatalogData,
    SeedCounts,
    SeedFields,
    SeedFormats,
)
from shop.models import (
    Category,
    Customer,
    CustomerProfile,
    OrderInfo,
    OrderItem,
    Product,
    ProductOffer,
    Promocode,
    Review,
    Seller,
    SellerRequisites,
)


class DatabaseSeeder:
    """Инкапсулирует изолированную логику генерации тестовых данных

    Attributes:
        _faker: экземпляр генератора Faker для русской локали
    """

    def __init__(self) -> None:
        """Инициализирует генератор тестовых данных"""
        self._faker = Faker(SeedFormats.LOCALE)

    @transaction.atomic
    def run(self) -> tuple[int, int, int] | None:
        """Запускает транзакционное наполнение всех 11 таблиц базы данных

        Returns:
            кортеж из числа созданных заказов, позиций и отзывов, либо None если база не пуста
        """
        if OrderInfo.objects.exists():
            return None

        child_categories = self._seed_categories()
        products         = self._seed_products(child_categories)
        sellers          = self._seed_sellers()
        offers           = self._seed_offers(products, sellers)
        customers        = self._seed_customers()
        promocodes       = self._seed_promocodes()
        orders_cnt, items_cnt = self._seed_orders(customers, offers, promocodes)
        reviews_cnt           = self._seed_reviews(customers, products)
        return orders_cnt, items_cnt, reviews_cnt

    def _random_past_datetime(self):
        """Генерирует случайную дату в прошлом в пределах заданной истории

        Returns:
            объект datetime с учетом часового пояса
        """
        seconds_offset = random.randint(1, SeedCounts.HISTORY_DAYS * SeedFormats.SECONDS_PER_DAY)
        return timezone.now() - timedelta(seconds=seconds_offset)

    def _seed_categories(self) -> list[Category]:
        """Создает двухуровневую иерархию реалистичных категорий товаров

        Returns:
            список созданных дочерних категорий
        """
        roots = [
            Category(name=root_name)
            for root_name in SeedCatalogData.CATEGORY_TREE
        ]
        created_roots = Category.objects.bulk_create(roots)
        root_map      = {cat.name: cat for cat in created_roots}

        children: list[Category] = []
        for root_name, sub_names in SeedCatalogData.CATEGORY_TREE.items():
            parent_obj = root_map[root_name]
            for sub_name in sub_names:
                children.append(Category(parent=parent_obj, name=sub_name))

        return Category.objects.bulk_create(children)

    def _seed_products(self, categories: list[Category]) -> list[Product]:
        """Создает карточки товаров строго в соответствующих им категориях

        Args:
            categories: список дочерних категорий

        Returns:
            список созданных товаров
        """
        products: list[Product] = []
        for cat in categories:
            base_titles = SeedCatalogData.PRODUCT_TEMPLATES.get(cat.name, ())
            for base_title in base_titles:
                for variant in SeedCatalogData.PRODUCT_VARIANTS:
                    title = SeedFormats.PRODUCT_TITLE.format(base=base_title, variant=variant)
                    desc  = SeedFormats.PRODUCT_DESC.format(category=cat.name, title=title)
                    products.append(Product(category=cat, name=title, description=desc))

        return Product.objects.bulk_create(products, batch_size=SeedCounts.BATCH_SIZE)

    def _seed_sellers(self) -> list[Seller]:
        """Создает продавцов с реалистичными названиями и их реквизиты (1:1)


        Returns:
            список созданных продавцов
        """
        sellers = [
            Seller(
                name=shop_name,
                contact_email=SeedFormats.SELLER_EMAIL.format(index=idx),
                rating=(
                    Decimal(random.randint(*SeedBounds.SELLER_RATING_TENTHS)) / SeedFormats.TEN_DECIMAL
                ),
            )
            for idx, shop_name in enumerate(SeedCatalogData.SHOP_NAMES, start=1)
        ]
        created_sellers = Seller.objects.bulk_create(sellers)

        requisites = [
            SellerRequisites(
                seller=seller,
                inn=self._faker.unique.numerify(SeedFormats.INN_PATTERN),
                bank_account=self._faker.numerify(SeedFormats.ACCOUNT_PATTERN),
            )
            for seller in created_sellers
        ]
        SellerRequisites.objects.bulk_create(requisites)
        return created_sellers

    def _seed_offers(self, products: list[Product], sellers: list[Seller]) -> list[ProductOffer]:
        """Создает уникальные торговые предложения продавцов на товары

        Args:
            products: список товаров
            sellers:  список продавцов

        Returns:
            список созданных торговых предложений
        """
        pairs: set[tuple[int, int]] = set()
        offers: list[ProductOffer]  = []

        while len(offers) < SeedCounts.OFFERS:
            product = random.choice(products)
            seller  = random.choice(sellers)
            key     = (product.pk, seller.pk)
            if key in pairs:
                continue

            pairs.add(key)
            offers.append(
                ProductOffer(
                    product=product,
                    seller=seller,
                    price=Decimal(random.randint(SeedBounds.PRICE_MIN, SeedBounds.PRICE_MAX)),
                    stock_quantity=random.randint(SeedBounds.STOCK_MIN, SeedBounds.STOCK_MAX),
                )
            )
        return ProductOffer.objects.bulk_create(offers, batch_size=SeedCounts.BATCH_SIZE)

    def _seed_customers(self) -> list[Customer]:
        """Создает покупателей и их профили (1:1)

        Returns:
            список созданных покупателей
        """
        customers = [
            Customer(
                first_name=self._faker.first_name(),
                last_name=self._faker.last_name(),
                email=SeedFormats.CUSTOMER_EMAIL.format(index=i),
            )
            for i in range(1, SeedCounts.CUSTOMERS + 1)
        ]
        created_customers = Customer.objects.bulk_create(customers, batch_size=SeedCounts.BATCH_SIZE)

        profiles = [
            CustomerProfile(
                customer=customer,
                phone=self._faker.unique.numerify(SeedFormats.PHONE_PATTERN),
                birth_date=self._faker.date_of_birth(
                    minimum_age=SeedBounds.BIRTH_AGE_MIN,
                    maximum_age=SeedBounds.BIRTH_AGE_MAX,
                ),
                gender=random.choice(GenderChoices.values),
            )
            for customer in created_customers
        ]
        CustomerProfile.objects.bulk_create(profiles, batch_size=SeedCounts.BATCH_SIZE)
        return created_customers

    def _seed_promocodes(self) -> list[Promocode]:
        """Создает набор действующих промокодов

        Returns:
            список созданных промокодов
        """
        promocodes = []
        for i in range(1, SeedCounts.PROMOCODES + 1):
            discount = random.randint(SeedBounds.DISCOUNT_MIN, SeedBounds.DISCOUNT_MAX)
            days     = random.randint(SeedBounds.PROMO_VALID_MIN_DAYS, SeedBounds.PROMO_VALID_MAX_DAYS)
            promocodes.append(
                Promocode(
                    code=SeedFormats.PROMO_CODE.format(index=i, discount=discount),
                    discount_percent=discount,
                    valid_until=timezone.now() + timedelta(days=days),
                )
            )
        return Promocode.objects.bulk_create(promocodes)


    def _seed_orders(
        self,
        customers: list[Customer],
        offers: list[ProductOffer],
        promocodes: list[Promocode],
    ) -> tuple[int, int]:
        """Создает заказы и их позиции с консистентным расчетом итоговой суммы

        Args:
            customers:  список покупателей
            offers:     список торговых предложений
            promocodes: список промокодов

        Returns:
            кортеж из количества созданных заказов и позиций
        """
        orders = [
            OrderInfo(
                customer=random.choice(customers),
                promocode=random.choice(promocodes) if random.random() < SeedBounds.PROMO_CHANCE else None,
                status=random.choice(OrderStatusChoices.values),
            )
            for _ in range(SeedCounts.ORDERS)
        ]
        created_orders = OrderInfo.objects.bulk_create(orders, batch_size=SeedCounts.BATCH_SIZE)

        items: list[OrderItem] = []
        for order in created_orders:
            chosen_offers = random.sample(
                offers,
                k=random.randint(SeedCounts.MIN_ORDER_ITEMS, SeedCounts.MAX_ORDER_ITEMS),
            )
            subtotal = DefaultValues.DECIMAL_ZERO
            for offer in chosen_offers:
                qty       = random.randint(SeedCounts.MIN_ITEM_QTY, SeedCounts.MAX_ITEM_QTY)
                subtotal += offer.price * qty
                items.append(
                    OrderItem(
                        order=order,
                        offer=offer,
                        quantity=qty,
                        price_at_purchase=offer.price,
                    )
                )

            if order.promocode:
                multiplier = (SeedFormats.PERCENT_BASE - order.promocode.discount_percent) / SeedFormats.PERCENT_BASE
                subtotal   = (subtotal * multiplier).quantize(SeedFormats.DECIMAL_QUANT)

            order.total_amount = subtotal
            order.order_date   = self._random_past_datetime()

        OrderItem.objects.bulk_create(items, batch_size=SeedCounts.BATCH_SIZE)
        OrderInfo.objects.bulk_update(
            created_orders,
            [SeedFields.TOTAL_AMOUNT, SeedFields.ORDER_DATE],
            batch_size=SeedCounts.BATCH_SIZE,
        )
        return len(created_orders), len(items)

    def _seed_reviews(self, customers: list[Customer], products: list[Product]) -> int:
        """Создает уникальные отзывы покупателей с тональностью под выставленную оценку

        Args:
            customers: список покупателей
            products:  список товаров

        Returns:
            количество созданных отзывов
        """
        pairs: set[tuple[int, int]] = set()
        reviews: list[Review]       = []

        while len(reviews) < SeedCounts.REVIEWS:
            customer = random.choice(customers)
            product  = random.choice(products)
            key      = (customer.pk, product.pk)
            if key in pairs:
                continue

            pairs.add(key)
            rating = random.randint(DomainBounds.REVIEW_RATING_MIN, DomainBounds.REVIEW_RATING_MAX)
            if random.random() >= SeedBounds.COMMENT_CHANCE:
                comment = DefaultValues.EMPTY_STRING
            elif rating >= SeedBounds.POSITIVE_RATING_MIN:
                comment = random.choice(SeedCatalogData.POSITIVE_REVIEWS)
            elif rating == SeedBounds.NEUTRAL_RATING:
                comment = random.choice(SeedCatalogData.NEUTRAL_REVIEWS)
            else:
                comment = random.choice(SeedCatalogData.NEGATIVE_REVIEWS)

            reviews.append(
                Review(
                    customer=customer,
                    product=product,
                    rating=rating,
                    comment=comment,
                )
            )

        created_reviews = Review.objects.bulk_create(reviews, batch_size=SeedCounts.BATCH_SIZE)
        for review in created_reviews:
            review.created_at = self._random_past_datetime()


        Review.objects.bulk_update(
            created_reviews,
            [SeedFields.CREATED_AT],
            batch_size=SeedCounts.BATCH_SIZE,
        )
        return len(created_reviews)