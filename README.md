# Inventory System — REST API

> A complete backend REST API for inventory, stock control, invoicing and goods dispatch, built with Python and Django REST Framework.

🇪🇸 [Leer en español](README.es.md)

Built as the final project of a Systems Engineering course.

<!-- Add screenshots here, with fictitious data only:
![Swagger UI](docs/screenshots/swagger.png)
![Excel report](docs/screenshots/report.png)
![Postman request](docs/screenshots/postman.png)
-->

## Table of contents

- [What it does](#what-it-does)
- [Design decisions](#design-decisions)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Environment variables](#environment-variables)
- [API overview](#api-overview)
- [Authentication](#authentication)
- [Excel reports](#excel-reports)
- [Testing the API with Postman](#testing-the-api-with-postman)
- [Possible next steps](#possible-next-steps)
- [License](#license)

## What it does

The system covers the full inventory cycle: products, stock, prices, images, expiration dates, suppliers, brands, dispatch locations and invoicing.

- Full CRUD for products, suppliers, brands and categories.
- Stock control through movements (`ENTRADA` / `SALIDA` / `AJUSTE`).
- Automatic stock update when a movement is registered.
- Low-stock alerts and alerts for products expiring soon (next 30 days).
- Price updates with change history.
- Product image upload (extension validation, 5 MB limit).
- Invoicing with states (`BORRADOR` → `EMITIDA` → `CANCELADA`).
- Goods dispatch that automatically deducts stock, and invoice cancellation that restores it.
- Dispatch locations with CRUD and soft delete.
- Four exportable Excel reports (`.xlsx`).
- JWT authentication, filters, search, ordering and pagination (20 items per page).
- Automatic Swagger UI documentation.
- CORS configured to integrate with a Flutter frontend.

## Design decisions

- **Stock is updated by a Django signal.** Registering an inventory movement automatically adjusts the product stock, so the movement history and the current stock stay consistent.
- **Invoices follow an explicit lifecycle.** Dispatching an invoice deducts stock and cancelling it reverses the inventory, so every stock change is tied to a business event.
- **Price changes keep a history** instead of overwriting the previous value.
- **Soft delete for dispatch locations,** so records that are referenced elsewhere are not lost.
- **Split settings (`base`, `development`, `production`)** and secrets loaded from environment variables with `python-decouple`, so nothing sensitive is committed.
- **JWT authentication** with an 8-hour access token and a 1-day refresh token.

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Framework | Django 4.x, Django REST Framework |
| Database | PostgreSQL |
| Authentication | JWT (`djangorestframework-simplejwt`) |
| Images | Pillow |
| Excel reports | openpyxl |
| Filtering | django-filter |
| API docs | drf-spectacular (Swagger / OpenAPI) |
| Configuration | python-decouple (`.env`) |
| CORS | django-cors-headers |
| Production server | Gunicorn |
| API testing | Postman |

## Project structure

```
sistema_inventario/
├─ apps/
│  ├─ productos/       # Product, price history
│  ├─ inventario/      # Inventory movements + stock signal
│  ├─ proveedores/     # Supplier, brand, category
│  ├─ facturacion/     # Invoice, invoice lines
│  ├─ locales/         # Dispatch locations
│  └─ reportes/        # 4 downloadable Excel reports
├─ config/
│  ├─ settings/
│  │  ├─ base.py
│  │  ├─ development.py
│  │  └─ production.py
│  ├─ urls.py
│  ├─ wsgi.py
│  └─ asgi.py
├─ manage.py
├─ requirements.txt
├─ .env.example
└─ .gitignore
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/arglea16/sistema_inventario.git
cd sistema_inventario
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows PowerShell
venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up PostgreSQL

```sql
CREATE DATABASE inventario_db;
CREATE USER inventario_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE inventario_db TO inventario_user;
GRANT ALL ON SCHEMA public TO inventario_user;
ALTER DATABASE inventario_db OWNER TO inventario_user;
```

> PostgreSQL 15+ requires the explicit `GRANT ALL ON SCHEMA public`.

### 5. Configure environment variables

Copy `.env.example` to `.env` and fill in the values (see below).

### 6. Run migrations and create an admin user

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 7. Start the server

```bash
# Development
python manage.py runserver

# Production
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

| URL | Description |
|---|---|
| `http://127.0.0.1:8000/admin/` | Django Admin |
| `http://127.0.0.1:8000/api/schema/swagger/` | Swagger UI |

## Environment variables

```env
SECRET_KEY=change-this-secret-key
DEBUG=True

DB_NAME=inventario_db
DB_USER=inventario_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

ALLOWED_HOSTS=localhost,127.0.0.1
```

> Never commit your `.env` file. It is already listed in `.gitignore`.

## API overview

All routes are under `/api/v1/`. Full interactive documentation is available in Swagger UI.

| Area | Main endpoints |
|---|---|
| Auth | `POST /auth/token/`, `POST /auth/token/refresh/` |
| Products | `/productos/`, `/productos/{id}/`, `/productos/{id}/subir-imagen/`, `/productos/{id}/actualizar-precio/`, `/productos/stock-bajo/`, `/productos/proximos-vencer/` |
| Inventory | `/movimientos/` |
| Suppliers | `/categorias/`, `/proveedores/`, `/marcas/` |
| Invoicing | `/facturas/`, `/facturas/{id}/despachar/`, `/facturas/{id}/cancelar/`, `/detalles-factura/` |
| Dispatch locations | `/locales/` |
| Reports | `/reportes/inventario/`, `/reportes/stock-bajo/`, `/reportes/facturas/`, `/reportes/vencimientos/` |

## Authentication

Every endpoint except `/auth/token/` requires the token in the header:

```
Authorization: Bearer <access_token>
```

- Access token: valid for 8 hours.
- Refresh token: valid for 1 day.

## Excel reports

Reports are downloaded as `.xlsx` files. The invoice report accepts date filters:

```
GET /api/v1/reportes/facturas/?desde=2026-01-01&hasta=2026-12-31
```

## Testing the API with Postman

1. Install Postman Desktop (recommended over the web version for `localhost`).
2. Create an environment with `base_url = http://127.0.0.1:8000/api/v1`.
3. In the `POST /auth/token/` request, add this script in the **Tests** tab to store the tokens automatically:

```javascript
const json = pm.response.json();
pm.environment.set('access_token', json.access);
pm.environment.set('refresh_token', json.refresh);
```

4. Use `Bearer {{access_token}}` as the authorization in the other requests.

## Possible next steps

- Automated tests for stock movements, dispatch and cancellation.
- Docker setup for one-command local installation.
- Continuous integration to run tests on every push.
- Frontend client (Flutter).

## License

<!-- Choose one and add a LICENSE file. On GitHub: Add file → Create new file → name it LICENSE → "Choose a license template". -->
Released under the MIT License. See the `LICENSE` file for details.
