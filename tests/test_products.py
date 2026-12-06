import pytest
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.products.models import Category, Product


@pytest.mark.django_db
def test_product_sku_must_be_unique():
    category = Category.objects.create(name="Electronics")

    Product.objects.create(
        sku="PHONE-001",
        name="Phone A",
        category=category,
        price=10000000,
        cost_price=8000000,
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Product.objects.create(
                sku="PHONE-001",
                name="Phone B",
                category=category,
                price=12000000,
                cost_price=9000000,
            )


@pytest.mark.django_db
def test_product_negative_price_is_rejected_by_database():
    category = Category.objects.create(name="Electronics")

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Product.objects.create(
                sku="PHONE-NEG",
                name="Invalid Phone",
                category=category,
                price=-100,
                cost_price=80,
            )


@pytest.mark.django_db
def test_category_cannot_be_deleted_if_products_exist():
    category = Category.objects.create(name="Electronics")

    Product.objects.create(
        sku="PHONE-002",
        name="Phone C",
        category=category,
        price=10000000,
        cost_price=8000000,
    )

    with pytest.raises(ProtectedError):
        category.delete()

    assert Category.objects.filter(pk=category.pk).exists()


@pytest.mark.django_db
def test_active_queryset_returns_only_active_products():
    category = Category.objects.create(name="Electronics")

    Product.objects.create(
        sku="PHONE-003",
        name="Active Phone",
        category=category,
        price=10000000,
        cost_price=8000000,
        is_active=True,
    )
    Product.objects.create(
        sku="PHONE-004",
        name="Inactive Phone",
        category=category,
        price=9000000,
        cost_price=7000000,
        is_active=False,
    )
    active_products = Product.objects.active()

    assert active_products.count() == 1
    assert active_products.first().sku == "PHONE-003"
