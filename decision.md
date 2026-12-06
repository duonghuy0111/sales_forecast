## Ngày 1: Dựng môi trường
## Ngày 2: Tách settings, ruff, pre-commit
## Ngày 3: Customer User đăng nhập bằng Email
## Ngày 4: Login/Logout và giao diện nền
## Ngày 5: Phân quyền
## Ngày 6: Hoàn thiện tuần 1
### Django Configuration & Production Security Review

**Localization**
- `LANGUAGE_CODE = "vi"`: sử dụng tiếng Việt cho nội dung được Django hỗ trợ bản địa hóa.
- `TIME_ZONE = "Asia/Ho_Chi_Minh"`: sử dụng múi giờ Việt Nam.

**Validation**
- `python manage.py check`: passed, no issues.
- `python manage.py check --deploy`: phát hiện 6 security warnings.

**Production Security Warnings**

| Check | Issue | Planned action |
|---|---|---|
| W004 | HSTS not configured | Enable HSTS after HTTPS deployment is verified |
| W008 | HTTPS redirect disabled | Configure HTTPS redirect at Django or reverse proxy |
| W009 | Weak or short SECRET_KEY | Generate and securely store a strong random secret |
| W012 | Session cookie is not Secure | Enable `SESSION_COOKIE_SECURE` under HTTPS |
| W016 | CSRF cookie is not Secure | Enable `CSRF_COOKIE_SECURE` under HTTPS |
| W018 | DEBUG is enabled | Set `DEBUG=False` in production |

**Decision**

Keep the current local development environment on HTTP. Do not enable HTTPS-only cookie settings, SSL redirects, or HSTS in development.

Address the warnings during production deployment, after HTTPS and reverse-proxy configuration are established. Never reuse development secrets in production.

These warnings are recorded as production deployment tasks, not treated as application runtime errors.
-------------------------------------------------------
## Ngày 7: Model sản phẩm
