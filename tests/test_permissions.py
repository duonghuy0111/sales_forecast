import pytest

from apps.accounts.models import User
from apps.accounts.permissions import has_perm


@pytest.mark.parametrize(
    "role,resource,action,expected",
    [
        # User permissons
        ("admin", "user", "view", True),
        ("warehouse", "user", "view", False),
        ("sales", "user", "view", False),
        # Product permissions
        ("admin", "product", "add", True),
        ("warehouse", "product", "add", True),
        ("sales", "product", "add", False),
        ("admin", "product", "change", True),
        ("warehouse", "product", "change", True),
        ("sales", "product", "change", False),
        # Order permissions
        ("admin", "order", "add", True),
        ("warehouse", "order", "add", False),
        ("sales", "order", "add", True),
    ],
)
def test_permission_matrix(role, resource, action, expected):
    user = User(role=role, is_active=True)
    assert has_perm(user, resource, action) is expected


def test_inactive_user_has_no_permission():
    user = User(role="admin", is_active=False)
    assert has_perm(user, "user", "view") is False


@pytest.mark.django_db
def test_anonymous_is_redirected_to_login(client):
    response = client.get("/users/")
    assert response.status_code == 302
    assert response.url.startswith("/accounts/login/")


@pytest.mark.django_db
def test_sales_gets_403_on_user_list(client):
    user = User.objects.create_user(
        "s@example.com",
        "pw-12345678",
        full_name="S",
        role="sales",
    )
    client.force_login(user)
    response = client.get("/users/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_warehouse_gets_403_on_user_list(client):
    user = User.objects.create_user(
        "w@example.com",
        "pw-12345678",
        full_name="Warehouse",
        role="warehouse",
    )
    client.force_login(user)
    response = client.get("/users/")
    assert response.status_code == 403


@pytest.mark.django_db
def test_admin_can_access_user_list(client):
    user = User.objects.create_user(
        "a@example.com",
        "pw-12345678",
        full_name="Admin",
        role="admin",
    )
    client.force_login(user)
    response = client.get("/users/")
    assert response.status_code == 200


@pytest.mark.parametrize(
    "resource,action",
    [
        ("unknown", "view"),
        ("user", "unknown"),
    ],
)
def test_unknown_resource_or_action_is_denied(resource, action):
    user = User(role="admin", is_active=True)
    assert has_perm(user, resource, action) is False


@pytest.mark.parametrize(
    "role, expected",
    [
        ("sales", False),
        ("admin", True),
    ],
)
def test_order_delete_permission(role, expected):
    user = User(role=role, is_active=True)
    assert has_perm(user, "order", "delete") is expected


@pytest.mark.django_db
def test_invalid_login_password_does_not_create_session(client):
    User.objects.create_user(
        "test@example.com",
        "correct-password",
        full_name="Test User",
        role="sales",
    )
    response = client.post(
        "/accounts/login/",
        {
            "username": "test@example.com",
            "password": "wrong-password",
        },
    )
    assert response.status_code == 200
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_logout_get_not_allowed(client):
    response = client.get("/accounts/logout/")
    assert response.status_code == 405


@pytest.mark.django_db
def test_logout_post_logs_user_out(client):
    user = User.objects.create_user(
        "logout@example.com",
        "password-123456",
        full_name="Logout User",
        role="sales",
    )
    client.force_login(user)
    response = client.post("/accounts/logout/")

    assert response.status_code == 302
    assert "_auth_user_id" not in client.session
