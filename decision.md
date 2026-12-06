# Week 1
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
# Week 2
## Ngày 1: Model sản phẩm
# Database Design Decisions

## 1. Order Item Price Snapshot

### Context

Product prices and costs may change over time.

If order history retrieves `price` and `cost_price` directly from the `products` table, historical order values may change whenever product prices are updated.

### Decision

Store `unit_price` and `unit_cost` directly in the `order_items` table.

- `unit_price`: Product selling price at the time of the transaction.
- `unit_cost`: Product cost price at the time of the transaction.

### Rationale

- Preserve historical transaction values.
- Ensure historical revenue and profit calculations remain accurate.
- Avoid depending on current product prices when viewing old orders.

### Trade-offs

- Some data is duplicated between `products` and `order_items`.
- The application must copy the current product prices into the order item when creating an order.

---

## 2. Forecast Scope Design

### Context

The system needs to generate demand forecasts based on four dimensions:

- Product
- Product Category
- Region
- Customer Type

Each forecast record must clearly represent one forecasting scope.

### Alternatives Considered

**Option A: Explicit nullable columns**

Use separate columns:

- `product_id`
- `category_id`
- `region_id`
- `customer_type`

**Option B: Polymorphic scope**

Use two columns:

- `scope`
- `target_id`

For example, `scope = 'product'` and `target_id = 5`.

### Decision

Choose Option A: Explicit nullable columns with ForeignKey relationships where applicable.

### Rationale

- The four forecasting dimensions are already defined.
- ForeignKey relationships provide database-level referential integrity for product, category and region.
- Queries are explicit and easier to understand.
- Avoids polymorphic references where one `target_id` needs to reference different tables.

### Scope Rules

Each forecast record must have exactly one populated scope field. The other three fields must be NULL.

Examples:

| Scope | product_id | category_id | region_id | customer_type |
|---|---:|---:|---:|---|
| Product | 5 | NULL | NULL | NULL |
| Category | NULL | 2 | NULL | NULL |
| Region | NULL | NULL | 3 | NULL |
| Customer Type | NULL | NULL | NULL | retail |

### Data Integrity Rules

1. Exactly one of the four scope fields must be non-NULL.
2. `customer_type` must be one of `retail`, `wholesale`, or `business`.
3. `predicted_qty` must be greater than or equal to 0.
4. `period_type` must be either `week` or `month`.

Enforce these rules using Django validation and database constraints where appropriate.

### Trade-offs

Advantages:
- Clear database structure.
- Referential integrity through ForeignKey constraints.
- Straightforward queries.
- Suitable for the current project requirements.

Disadvantages:
- Adding a new forecasting dimension requires a schema migration.
- Nullable columns require validation to prevent invalid scope combinations.
- Supporting combined dimensions requires a new design decision.

### Future Considerations

If the business requires combined forecasting scopes, such as forecasting a product category within a specific region, reconsider the current design.

A normalized forecast-dimension model may be considered if the number of dimensions or combinations grows.

Combined scopes are not supported in version 1 unless explicitly required by the business.

## Ngày 2: Dữ liệu mẫu và trang danh sách
## Ngày 3: Tìm kiếm và lọc
