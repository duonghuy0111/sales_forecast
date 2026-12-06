import pytest
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.accounts.models import User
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


@pytest.mark.django_db
def test_anonymous_is_redirected_from_product_list(client):
    response = client.get("/products/")
    assert response.status_code == 302
    assert response.url.startswith("/accounts/login/")


@pytest.mark.parametrize("role", ["admin", "warehouse", "sales"])
@pytest.mark.django_db
def test_all_roles_can_access_product_list(client, role):
    user = User.objects.create_user(
        f"{role}@example.com",
        "pw-12345678",
        full_name=role,
        role=role,
    )
    client.force_login(user)

    response = client.get("/products/")
    assert response.status_code == 200


@pytest.mark.django_db
def test_product_list_pagination(client):
    category = Category.objects.create(name="Pagination Category")

    user = User.objects.create_user(
        "pagination@example.com",
        "pw-12345678",
        full_name="Pagination User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.bulk_create(
        [
            Product(
                sku=f"PAGE-{i:03d}",
                name=f"Pagination Product {i:03d}",
                category=category,
                price=100000,
                cost_price=80000,
                is_active=True,
            )
            for i in range(25)
        ]
    )

    page_1 = client.get("/products/")
    page_2 = client.get("/products/?page=2")

    assert page_1.status_code == 200
    assert page_2.status_code == 200
    assert len(page_1.context["products"]) == 20
    assert len(page_2.context["products"]) == 5


@pytest.mark.django_db
def test_product_list_pagination_preserves_filters(client):
    category = Category.objects.create(name="Laptop Category")

    user = User.objects.create_user(
        "filter-pagination@example.com",
        "pw-12345678",
        full_name="Filter Pagination User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.bulk_create(
        [
            Product(
                sku=f"LAPTOP-{i:03d}",
                name=f"Laptop Product {i:03d}",
                category=category,
                price=100000,
                cost_price=80000,
                is_active=True,
            )
            for i in range(21)
        ]
    )

    response = client.get("/products/?q=Laptop&page=2")

    assert response.status_code == 200
    assert len(response.context["products"]) == 1
    assert response.context["products"][0].name == "Laptop Product 020"

    content = response.content.decode()
    assert 'href="?q=Laptop&amp;page=1"' in content


@pytest.mark.django_db
def test_inactive_product_is_not_displayed(client):
    category = Category.objects.create(name="Inactive Category")

    user = User.objects.create_user(
        "inactive@example.com",
        "pw-12345678",
        full_name="Inactive User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="INACTIVE-001",
        name="Hidden Product",
        category=category,
        price=100000,
        cost_price=80000,
        is_active=False,
    )
    response = client.get("/products/")

    assert response.status_code == 200
    assert "Hidden Product" not in response.content.decode()
    assert len(response.context["products"]) == 0


@pytest.mark.django_db
def test_product_list_uses_select_related(
    client,
    django_assert_max_num_queries,
):
    category = Category.objects.create(name="Query Test Category")

    user = User.objects.create_user(
        "query@example.com",
        "pw-12345678",
        full_name="Query User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.bulk_create(
        [
            Product(
                sku=f"QUERY-{i:03d}",
                name=f"Query Product {i:03d}",
                category=category,
                price=100000,
                cost_price=80000,
                is_active=True,
            )
            for i in range(20)
        ]
    )

    with django_assert_max_num_queries(5):
        response = client.get("/products/")

    assert response.status_code == 200
    assert len(response.context["products"]) == 20


@pytest.mark.django_db
def test_product_list_is_ordered_by_sku(client):
    category = Category.objects.create(name="Ordering Category")

    user = User.objects.create_user(
        "ordering@example.com",
        "pw-12345678",
        full_name="Ordering User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="SKU-003",
        name="Apple",
        category=category,
        price=100000,
        cost_price=80000,
    )
    Product.objects.create(
        sku="SKU-001",
        name="Zebra",
        category=category,
        price=100000,
        cost_price=80000,
    )
    Product.objects.create(
        sku="SKU-002",
        name="Mango",
        category=category,
        price=100000,
        cost_price=80000,
    )
    response = client.get("/products/")

    assert response.status_code == 200
    assert [product.sku for product in response.context["products"]] == [
        "SKU-001",
        "SKU-002",
        "SKU-003",
    ]


@pytest.mark.django_db
def test_product_search_by_name(client):
    category = Category.objects.create(name="Search Category")
    user = User.objects.create_user(
        "search-name@example.com",
        "pw-12345678",
        full_name="Search User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="DELL-001",
        name="Laptop Dell",
        category=category,
        price=100000,
        cost_price=80000,
    )
    Product.objects.create(
        sku="PHONE-001",
        name="iPhone 17",
        category=category,
        price=200000,
        cost_price=150000,
    )
    response = client.get("/products/?q=Laptop")
    assert response.status_code == 200
    assert [p.name for p in response.context["products"]] == ["Laptop Dell"]


@pytest.mark.django_db
def test_product_search_by_sku(client):
    category = Category.objects.create(name="SKU Search Category")
    user = User.objects.create_user(
        "search-sku@example.com",
        "pw-12345678",
        full_name="SKU Search User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="DELL-001",
        name="Computer A",
        category=category,
        price=100000,
        cost_price=80000,
    )
    Product.objects.create(
        sku="PHONE-001",
        name="Computer B",
        category=category,
        price=100000,
        cost_price=80000,
    )
    response = client.get("/products/?q=DELL-001")
    assert response.status_code == 200
    assert [p.sku for p in response.context["products"]] == ["DELL-001"]


@pytest.mark.django_db
def test_product_search_is_case_insensitive(client):
    category = Category.objects.create(name="Case Category")
    user = User.objects.create_user(
        "search-case@example.com",
        "pw-12345678",
        full_name="Case User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="LAPTOP-001",
        name="Laptop Dell",
        category=category,
        price=100000,
        cost_price=80000,
    )

    response = client.get("/products/?q=lApToP")

    assert response.status_code == 200
    assert [p.name for p in response.context["products"]] == ["Laptop Dell"]


@pytest.mark.django_db
def test_product_filter_by_category(client):
    category_a = Category.objects.create(name="Category A")
    category_b = Category.objects.create(name="Category B")
    user = User.objects.create_user(
        "category-filter@example.com",
        "pw-12345678",
        full_name="Category User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="CAT-A",
        name="Product A",
        category=category_a,
        price=100000,
        cost_price=80000,
    )
    Product.objects.create(
        sku="CAT-B",
        name="Product B",
        category=category_b,
        price=100000,
        cost_price=80000,
    )

    response = client.get(f"/products/?category={category_a.pk}")

    assert response.status_code == 200
    assert [p.sku for p in response.context["products"]] == ["CAT-A"]


@pytest.mark.parametrize(
    ("stock", "quantities", "expected_skus"),
    [
        ("out", [0, 5, 10], ["STOCK-000"]),
        ("low", [0, 5, 10], ["STOCK-005"]),
        ("in", [0, 5, 10], ["STOCK-010"]),
    ],
)
@pytest.mark.django_db
def test_product_filter_by_stock(client, stock, quantities, expected_skus):
    category = Category.objects.create(name="Stock Category")
    user = User.objects.create_user(
        f"stock-{stock}@example.com",
        "pw-12345678",
        full_name="Stock User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.bulk_create(
        [
            Product(
                sku=f"STOCK-{qty:03d}",
                name=f"Product {qty}",
                category=category,
                price=100000,
                cost_price=80000,
                stock_qty=qty,
                is_active=True,
            )
            for qty in quantities
        ]
    )

    response = client.get(f"/products/?stock={stock}")

    assert response.status_code == 200
    assert [p.sku for p in response.context["products"]] == expected_skus


@pytest.mark.django_db
def test_product_filters_can_be_combined(client):
    category_a = Category.objects.create(name="Combined A")
    category_b = Category.objects.create(name="Combined B")
    user = User.objects.create_user(
        "combined@example.com",
        "pw-12345678",
        full_name="Combined User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="LAPTOP-A",
        name="Laptop Dell",
        category=category_a,
        price=100000,
        cost_price=80000,
        stock_qty=5,
    )
    Product.objects.create(
        sku="LAPTOP-B",
        name="Laptop HP",
        category=category_b,
        price=100000,
        cost_price=80000,
        stock_qty=5,
    )
    Product.objects.create(
        sku="PHONE-A",
        name="Phone",
        category=category_a,
        price=100000,
        cost_price=80000,
        stock_qty=5,
    )

    response = client.get(f"/products/?q=Laptop&category={category_a.pk}&stock=low")

    assert response.status_code == 200
    assert [p.sku for p in response.context["products"]] == ["LAPTOP-A"]


@pytest.mark.django_db
def test_invalid_category_filter_returns_200(client):
    user = User.objects.create_user(
        "invalid-category@example.com",
        "pw-12345678",
        full_name="Invalid Category User",
        role="admin",
    )
    client.force_login(user)

    response = client.get("/products/?category=abc")

    assert response.status_code == 200
    assert len(response.context["products"]) == 0


@pytest.mark.django_db
def test_product_search_is_safe_from_sql_injection(client):
    category = Category.objects.create(name="SQL Category")
    user = User.objects.create_user(
        "sql@example.com",
        "pw-12345678",
        full_name="SQL User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.create(
        sku="SQL-001",
        name="Normal Product",
        category=category,
        price=100000,
        cost_price=80000,
    )

    response = client.get("/products/", {"q": "' OR '1'='1"})

    assert response.status_code == 200
    assert len(response.context["products"]) == 0


@pytest.mark.django_db
def test_product_search_escapes_xss_payload(client):
    Category.objects.create(name="XSS Category")
    user = User.objects.create_user(
        "xss@example.com",
        "pw-12345678",
        full_name="XSS User",
        role="admin",
    )
    client.force_login(user)

    payload = "<script>alert(1)</script>"

    response = client.get("/products/", {"q": payload})

    assert response.status_code == 200
    assert payload not in response.content.decode()


@pytest.mark.django_db
def test_filtered_product_list_uses_limited_queries(
    client,
    django_assert_max_num_queries,
):
    category = Category.objects.create(name="Performance Category")
    user = User.objects.create_user(
        "filter-performance@example.com",
        "pw-12345678",
        full_name="Filter Performance User",
        role="admin",
    )
    client.force_login(user)

    Product.objects.bulk_create(
        [
            Product(
                sku=f"PERF-{i:03d}",
                name=f"Laptop {i:03d}",
                category=category,
                price=100000,
                cost_price=80000,
                stock_qty=5,
                is_active=True,
            )
            for i in range(20)
        ]
    )

    with django_assert_max_num_queries(6):
        response = client.get("/products/?q=Laptop&stock=low")

    assert response.status_code == 200
    assert len(response.context["products"]) == 20
