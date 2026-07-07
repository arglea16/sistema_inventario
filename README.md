#  Sistema de Inventario

Backend REST API completo para gestión de inventario, stock, facturación y despacho de mercancía.


---

##  Tabla de Contenidos

- [Descripción](#descripción)
- [Funcionalidades](#funcionalidades)
- [Stack Tecnológico](#stack-tecnológico)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Instalación](#instalación)
- [Variables de Entorno](#variables-de-entorno)
- [Migraciones](#migraciones)
- [Ejecutar el Servidor](#ejecutar-el-servidor)
- [Endpoints](#endpoints)
- [Autenticación JWT](#autenticación-jwt)
- [Reportes Excel](#reportes-excel)
- [Pruebas con Postman](#pruebas-con-postman)
- [Roadmap](#roadmap)

---

## Descripción

Sistema de inventario completo desarrollado con Python y Django REST Framework.
Gestiona el ciclo completo: productos, stock, precios, imágenes, vencimientos,
proveedores, marcas, locales de despacho y facturación, con exportación de
reportes en Excel y documentación automática Swagger UI.

---

## Funcionalidades

-  CRUD completo de Productos, Proveedores, Marcas y Categorías
-  Control de stock con movimientos (ENTRADA / SALIDA / AJUSTE)
-  Signal automático que actualiza stock al registrar un movimiento
-  Alertas de stock bajo (`GET /productos/stock-bajo/`)
-  Alertas de productos próximos a vencer (`GET /productos/proximos-vencer/`)
-  Actualización de precios con historial de cambio
-  Carga de imágenes de productos (validación por extensión, máx 5MB)
-  Módulo de Facturación con estados (BORRADOR → EMITIDA → CANCELADA)
-  Despacho de mercancía con descuento automático de stock
-  Cancelación de facturas con reversión de inventario
-  Locales de Despacho con CRUD y soft delete
-  4 reportes exportables en Excel (.xlsx) con openpyxl
-  Autenticación JWT (access 8h + refresh 1 día)
-  Filtros, búsqueda y ordenamiento en todos los endpoints
-  Paginación automática (20 elementos por página)
-  Documentación automática Swagger UI
-  CORS configurado para integración con frontend Flutter

---

## Stack Tecnológico

| Capa            | Tecnología                           |
|-----------------|--------------------------------------|
| Lenguaje        | Python 3.11+                         |
| Framework       | Django 4.x + Django REST Framework   |
| Base de datos   | PostgreSQL 18                        |
| Auth            | JWT — djangorestframework-simplejwt  |
| Imágenes        | Pillow                               |
| Reportes Excel  | openpyxl                             |
| Filtros         | django-filter                        |
| Docs API        | drf-spectacular (Swagger/OpenAPI)    |
| Config segura   | python-decouple (.env)               |
| CORS            | django-cors-headers                  |
| Servidor prod.  | Gunicorn                             |
| Pruebas API     | Postman Desktop                      |

---

## Estructura del Proyecto

```
sistema_inventario/
  ├─ apps/
  │   ├─ productos/       # Producto, HistorialPrecio
  │   ├─ inventario/      # MovimientoInventario + signal stock
  │   ├─ proveedores/     # Proveedor, Marca, Categoria
  │   ├─ facturacion/     # Factura, DetalleFactura
  │   ├─ locales/         # LocalDespacho
  │   └─ reportes/        # 4 reportes Excel descargables
  ├─ config/
  │   ├─ settings/
  │   │   ├─ base.py          # Configuración base
  │   │   ├─ development.py   # DEBUG=True, CORS abierto
  │   │   └─ production.py    # DEBUG=False, seguridad
  │   ├─ urls.py
  │   ├─ wsgi.py
  │   └─ asgi.py
  ├─ media/               # Imágenes subidas (no versionar)
  ├─ venv/                # Entorno virtual (no versionar)
  ├─ manage.py
  ├─ requirements.txt
  ├─ .env                 # Variables de entorno (no versionar)
  ├─ .env.example         # Plantilla de variables
  └─ .gitignore
```

---

## Instalación

### 1. Clonar o crear la carpeta del proyecto

```bash
mkdir sistema_inventario
cd sistema_inventario
```

### 2. Crear y activar el entorno virtual

```bash
# Crear
python -m venv venv

# Activar — Linux/Mac
source venv/bin/activate

# Activar — Windows PowerShell
venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar PostgreSQL

```sql
CREATE DATABASE inventario_db;
CREATE USER inventario_user WITH PASSWORD 'tu_password';
GRANT ALL PRIVILEGES ON DATABASE inventario_db TO inventario_user;
GRANT ALL ON SCHEMA public TO inventario_user;
ALTER DATABASE inventario_db OWNER TO inventario_user;
```

>  PostgreSQL 15+ requiere el `GRANT ALL ON SCHEMA public` explícito.

---

## Variables de Entorno

Copia `.env.example` como `.env` y completa los valores:

```env
SECRET_KEY=django-insecure-cambia-esta-clave
DEBUG=True

DB_NAME=inventario_db
DB_USER=inventario_user
DB_PASSWORD=tu_password_segura
DB_HOST=localhost
DB_PORT=5432

ALLOWED_HOSTS=localhost,127.0.0.1
```

> **Nunca subir `.env` a Git.** Ya está en el `.gitignore`.

---

## Migraciones

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

---

## Ejecutar el Servidor

```bash
# Desarrollo
python manage.py runserver

# Producción
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

| URL | Descripción |
|-----|-------------|
| `http://127.0.0.1:8000/admin/` | Django Admin |
| `http://127.0.0.1:8000/api/schema/swagger/` | Swagger UI |

---

## Endpoints

### Auth
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/auth/token/` | Login — access + refresh token |
| POST | `/api/v1/auth/token/refresh/` | Renovar access token |

### Productos
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET/POST | `/api/v1/productos/` | Listar / Crear |
| GET/PUT/PATCH/DELETE | `/api/v1/productos/{id}/` | Detalle / Editar / Eliminar |
| POST | `/api/v1/productos/{id}/subir-imagen/` | Subir imagen |
| GET | `/api/v1/productos/stock-bajo/` | Alertas stock bajo |
| GET | `/api/v1/productos/proximos-vencer/` | Vencen en 30 días |
| PATCH | `/api/v1/productos/{id}/actualizar-precio/` | Cambiar precio con historial |

### Inventario
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET/POST | `/api/v1/movimientos/` | Listar / Registrar movimiento |

### Proveedores
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET/POST | `/api/v1/categorias/` | Listar / Crear categorías |
| GET/POST | `/api/v1/proveedores/` | Listar / Crear proveedores |
| GET/POST | `/api/v1/marcas/` | Listar / Crear marcas |

### Facturación
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET/POST | `/api/v1/facturas/` | Listar / Crear facturas |
| GET | `/api/v1/facturas/{id}/` | Detalle con detalles anidados |
| POST | `/api/v1/facturas/{id}/despachar/` | Despachar — descuenta stock |
| POST | `/api/v1/facturas/{id}/cancelar/` | Cancelar — revierte stock |
| GET/POST | `/api/v1/detalles-factura/` | Listar / Agregar líneas |

### Locales
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET/POST | `/api/v1/locales/` | Listar / Crear locales |

### Reportes Excel
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/reportes/inventario/` | Inventario completo multi-hoja |
| GET | `/api/v1/reportes/stock-bajo/` | Productos bajo el mínimo |
| GET | `/api/v1/reportes/facturas/` | Facturas (filtros `?desde=` `?hasta=`) |
| GET | `/api/v1/reportes/vencimientos/` | Próximos a vencer |

---

## Autenticación JWT

Todos los endpoints (excepto `/auth/token/`) requieren el token en el header:

```
Authorization: Bearer <access_token>
```

- **access_token**: válido 8 horas
- **refresh_token**: válido 1 día

---

## Reportes Excel

Los reportes se descargan como archivos `.xlsx` directamente desde Postman
usando **Send and Download**, o desde Flutter con `dio` y `open_file`.

Filtros disponibles en el reporte de facturas:
```
GET /api/v1/reportes/facturas/?desde=2026-01-01&hasta=2026-12-31
```

---

## Pruebas con Postman

1. Instalar **Postman Desktop** (recomendado sobre la versión web para localhost)
2. Crear environment `Inventario Dev`:
   - `base_url` = `http://127.0.0.1:8000/api/v1`
   - `access_token` = (se llena automáticamente)
3. En el request `POST /auth/token/` agregar en **Tests**:
```javascript
const json = pm.response.json();
pm.environment.set('access_token', json.access);
pm.environment.set('refresh_token', json.refresh);
```
4. En cada request usar `Bearer {{access_token}}` como autorización

---

## Roadmap

| Semana | Módulos | Estado |
|--------|---------|--------|
| 1 | Entorno, modelos base, auth JWT, CRUD Productos |  Completado |
| 2 | Stock, movimientos, alertas, imágenes, precios |  Completado |
| 3 | Facturación, locales, despacho, cancelación |  Completado |
| 4 | Reportes Excel, CORS, Swagger, producción |  Completado |

---

## Licencia

Proyecto de desarrollo privado. Todos los derechos reservados.