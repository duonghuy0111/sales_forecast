from .models import User

R = User.Role
ALL = {R.ADMIN, R.WAREHOUSE, R.SALES}

PERMISSIONS = {
    "dashboard": {"view": ALL},
    "product": {
        "view": ALL,
        "add": {R.ADMIN, R.WAREHOUSE},
        "change": {R.ADMIN, R.WAREHOUSE},
        "delete": {R.ADMIN, R.WAREHOUSE},
    },
    "order": {
        "view": ALL,
        "add": {R.ADMIN, R.SALES},
        "change": {R.ADMIN, R.SALES},
        "delete": {R.ADMIN},
    },
    "report": {"view": ALL},
    "user": {a: {R.ADMIN} for a in ("view", "add", "change", "delete")},
}


def has_perm(user, resource: str, action: str) -> bool:
    if not (user.is_authenticated and user.is_active):
        return False
    return user.role in PERMISSIONS.get(resource, {}).get(action, set())
