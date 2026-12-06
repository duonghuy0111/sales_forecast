# Sales Forecast System

Hệ thống quản lý dữ liệu bán hàng và hỗ trợ dự báo nhu cầu sản phẩm, hướng đến việc giúp doanh nghiệp theo dõi hoạt động kinh doanh và hỗ trợ lập kế hoạch tồn kho.

> **Project status:** Current implementation focuses on authentication, role-based authorization, and the initial application interface. Product, customer, order, inventory, and forecasting modules are part of the planned business scope and should not be considered fully implemented yet.

## Screenshots

### Login

![Login](docs/screenshots/login.png)

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### User Management

![User Management](docs/screenshots/users.png)

## Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Backend Framework | Django 5.x |
| Database | MySQL 8.0 |
| Database Driver | mysqlclient |
| Environment Configuration | django-environ |
| Frontend | Django Templates, Bootstrap 5 |
| Password Hashing | Argon2 |
| Image Processing | Pillow |
| Testing | pytest, pytest-django |
| Code Quality | Ruff, pre-commit |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Current Features

- Custom user model with email-based authentication.
- Password hashing using Argon2.
- Three user roles: Admin, Warehouse, and Sales.
- Centralized role-based permission matrix.
- Login and logout functionality.
- Role-protected user management page.
- Access-denied page (HTTP 403).
- Shared application layout using Django Templates.

## Role-Based Permission Matrix

| Resource | Action | Admin | Warehouse | Sales |
|---|---|:---:|:---:|:---:|
| Dashboard | View | ✓ | ✓ | ✓ |
| Product | View | ✓ | ✓ | ✓ |
| Product | Add | ✓ | ✓ | ✗ |
| Product | Change | ✓ | ✓ | ✗ |
| Product | Delete | ✓ | ✓ | ✗ |
| Order | View | ✓ | ✓ | ✓ |
| Order | Add | ✓ | ✗ | ✓ |
| Order | Change | ✓ | ✗ | ✓ |
| Order | Delete | ✓ | ✗ | ✗ |
| Report | View | ✓ | ✓ | ✓ |
| User | View | ✓ | ✗ | ✗ |
| User | Add | ✓ | ✗ | ✗ |
| User | Change | ✓ | ✗ | ✗ |
| User | Delete | ✓ | ✗ | ✗ |

**Authorization policy:** Access is denied by default. Unauthenticated or inactive users cannot access protected resources. Unknown resources and actions are also denied.

## Database Schema

The following ERD represents the currently implemented database schema, including the custom user model and Django authentication, authorization, session, and admin tables.

![Database ERD](docs/erd.png)

> Business domain tables such as products, customers, orders, inventory movements, and forecasts are planned but are not yet part of the current database schema.

## Project Structure

```text
sales_forecast/
├── apps/
│   ├── accounts/
│   └── core/
├── config/
│   └── settings/
├── docs/
│   ├── erd.png
│   └── screenshots/
│       ├── login.png
│       ├── dashboard.png
│       └── users.png
├── requirements/
│   ├── base.txt
│   └── dev.txt
├── static/
├── templates/
├── tests/
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── manage.py
```

## Requirements

- Git
- Docker Desktop with Docker Compose
- A web browser

Python is installed inside the Docker image, so a local Python installation is not required to run the application through Docker Compose.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/duonghuy0111/sales_forecast.git
cd sales_forecast
```

### 2. Configure environment variables

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

Update `.env` with appropriate local credentials. Do not commit `.env` or expose production secrets.

### 3. Build and start services

```bash
docker compose up --build -d
```

The application uses two services:

- `db`: MySQL 8.0.
- `web`: Django development server.

The web service waits for the database health check before starting.

### 4. Apply database migrations

```bash
docker compose exec web python manage.py migrate
```

### 5. Create an administrator account

```bash
docker compose exec web python manage.py createsuperuser
```

Follow the prompts to enter email, full name, and password.

### 6. Access the application

Open:

```text
http://localhost:8000
```

### 7. Run tests

```bash
docker compose exec web pytest
```

### 8. Check Django configuration

```bash
docker compose exec web python manage.py check
```

### 9. Stop services

```bash
docker compose down
```

To stop services without deleting the database volume, use the command above. Avoid `docker compose down -v` unless you intentionally want to delete the persisted database data.

## Demo Account

A local administrator account has been verified in the development environment:

| Field | Value |
|---|---|
| Email | `admin@gmail.com` |
| Role | Admin |
| Password | Not published |

For a fresh installation, create an administrator account using the `createsuperuser` command above.

## Development Notes

- `DEBUG=True` is intended for local development only.
- Use a strong, unique `SECRET_KEY` outside local development.
- Do not commit `.env`, database credentials, or real user passwords.
- Run tests before committing changes.
- Production security settings and deployment configuration should be reviewed before production use.

## License

No license has been specified yet.
