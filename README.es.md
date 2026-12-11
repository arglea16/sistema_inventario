# Sistema de Inventario — API REST

> Backend REST API completo para la gestión de inventario, control de stock, facturación y despacho de mercancía, desarrollado con Python y Django REST Framework.

🇬🇧 [Read in English](README.md)

Desarrollado como proyecto final de una materia de Ingeniería de Sistemas.

<!-- Agrega capturas aquí, solo con datos ficticios:
![Swagger UI](docs/screenshots/swagger.png)
![Reporte Excel](docs/screenshots/report.png)
![Petición en Postman](docs/screenshots/postman.png)
-->

## Tabla de contenidos

- [Qué hace](#qué-hace)
- [Decisiones de diseño](#decisiones-de-diseño)
- [Tecnologías](#tecnologías)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Instalación](#instalación)
- [Variables de entorno](#variables-de-entorno)
- [Resumen de la API](#resumen-de-la-api)
- [Autenticación](#autenticación)
- [Reportes Excel](#reportes-excel)
- [Pruebas con Postman](#pruebas-con-postman)
- [Posibles mejoras](#posibles-mejoras)
- [Licencia](#licencia)

## Qué hace

El sistema cubre el ciclo completo del inventario: productos, stock, precios, imágenes, vencimientos, proveedores, marcas, locales de despacho y facturación.

- CRUD completo de productos, proveedores, marcas y categorías.
- Control de stock mediante movimientos (`ENTRADA` / `SALIDA` / `AJUSTE`).
- Actualización automática del stock al registrar un movimiento.
- Alertas de stock bajo y de productos próximos a vencer (30 días).
- Actualización de precios con historial de cambios.
- Carga de imágenes de productos (validación de extensión, máximo 5 MB).
- Facturación con estados (`BORRADOR` → `EMITIDA` → `CANCELADA`).
- Despacho de mercancía que descuenta el stock automáticamente, y cancelación de facturas que lo restituye.
- Locales de despacho con CRUD y borrado lógico (soft delete).
- Cuatro reportes exportables en Excel (`.xlsx`).
- Autenticación JWT, filtros, búsqueda, ordenamiento y paginación (20 elementos por página).
- Documentación automática con Swagger UI.
- CORS configurado para integrarse con un frontend en Flutter.

## Decisiones de diseño

- **El stock se actualiza con una *signal* de Django.** Al registrar un movimiento de inventario se ajusta automáticamente el stock del producto, de modo que el historial de movimientos y el stock actual se mantienen consistentes.
- **Las facturas siguen un ciclo de vida explícito.** Despachar una factura descuenta el stock y cancelarla revierte el inventario, así cada cambio de stock queda ligado a un evento del negocio.
- **Los cambios de precio guardan un historial** en lugar de sobrescribir el valor anterior.
- **Borrado lógico en los locales de despacho,** para no perder registros que se referencian en otras tablas.
- **Configuración dividida (`base`, `development`, `production`)** y secretos cargados desde variables de entorno con `python-decouple`, para que nada sensible se suba al repositorio.
- **Autenticación JWT** con token de acceso de 8 horas y token de refresco de 1 día.

## Tecnologías

| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.11+ |
| Framework | Django 4.x, Django REST Framework |
| Base de datos | PostgreSQL |
| Autenticación | JWT (`djangorestframework-simplejwt`) |
| Imágenes | Pillow |
| Reportes Excel | openpyxl |
| Filtros | django-filter |
| Documentación de la API | drf-spectacular (Swagger / OpenAPI) |
| Configuración | python-decouple (`.env`) |
| CORS | django-cors-headers |
| Servidor de producción | Gunicorn |
| Pruebas de la API | Postman |

## Estructura del proyecto

```
sistema_inventario/
├─ apps/
│  ├─ productos/       # Producto, historial de precios
│  ├─ inventario/      # Movimientos de inventario + signal de stock
│  ├─ proveedores/     # Proveedor, marca, categoría
│  ├─ facturacion/     # Factura, detalle de factura
│  ├─ locales/         # Locales de despacho
│  └─ reportes/        # 4 reportes Excel descargables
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

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/arglea16/sistema_inventario.git
cd sistema_inventario
```

### 2. Crear y activar el entorno virtual

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows PowerShell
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

> PostgreSQL 15+ requiere el `GRANT ALL ON SCHEMA public` explícito.

### 5. Configurar las variables de entorno

Copia `.env.example` como `.env` y completa los valores (ver más abajo).

### 6. Ejecutar migraciones y crear un usuario administrador

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 7. Iniciar el servidor

```bash
# Desarrollo
python manage.py runserver

# Producción
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

| URL | Descripción |
|---|---|
| `http://127.0.0.1:8000/admin/` | Django Admin |
| `http://127.0.0.1:8000/api/schema/swagger/` | Swagger UI |

## Variables de entorno

```env
SECRET_KEY=cambia-esta-clave-secreta
DEBUG=True

DB_NAME=inventario_db
DB_USER=inventario_user
DB_PASSWORD=tu_password_segura
DB_HOST=localhost
DB_PORT=5432

ALLOWED_HOSTS=localhost,127.0.0.1
```

> Nunca subas tu archivo `.env` a Git. Ya está incluido en el `.gitignore`.

## Resumen de la API

Todas las rutas están bajo `/api/v1/`. La documentación interactiva completa está en Swagger UI.

| Área | Endpoints principales |
|---|---|
| Autenticación | `POST /auth/token/`, `POST /auth/token/refresh/` |
| Productos | `/productos/`, `/productos/{id}/`, `/productos/{id}/subir-imagen/`, `/productos/{id}/actualizar-precio/`, `/productos/stock-bajo/`, `/productos/proximos-vencer/` |
| Inventario | `/movimientos/` |
| Proveedores | `/categorias/`, `/proveedores/`, `/marcas/` |
| Facturación | `/facturas/`, `/facturas/{id}/despachar/`, `/facturas/{id}/cancelar/`, `/detalles-factura/` |
| Locales de despacho | `/locales/` |
| Reportes | `/reportes/inventario/`, `/reportes/stock-bajo/`, `/reportes/facturas/`, `/reportes/vencimientos/` |

## Autenticación

Todos los endpoints, excepto `/auth/token/`, requieren el token en el encabezado:

```
Authorization: Bearer <access_token>
```

- Token de acceso: válido 8 horas.
- Token de refresco: válido 1 día.

## Reportes Excel

Los reportes se descargan como archivos `.xlsx`. El reporte de facturas acepta filtros por fecha:

```
GET /api/v1/reportes/facturas/?desde=2026-01-01&hasta=2026-12-31
```

## Pruebas con Postman

1. Instala Postman Desktop (recomendado sobre la versión web para `localhost`).
2. Crea un entorno con `base_url = http://127.0.0.1:8000/api/v1`.
3. En la petición `POST /auth/token/`, agrega este script en la pestaña **Tests** para guardar los tokens automáticamente:

```javascript
const json = pm.response.json();
pm.environment.set('access_token', json.access);
pm.environment.set('refresh_token', json.refresh);
```

4. En las demás peticiones usa `Bearer {{access_token}}` como autorización.

## Posibles mejoras

- Pruebas automáticas para los movimientos de stock, el despacho y la cancelación.
- Configuración con Docker para instalar localmente con un solo comando.
- Integración continua para ejecutar las pruebas en cada push.
- Cliente frontend (Flutter).

## Licencia

<!-- Elige una y agrega un archivo LICENSE. En GitHub: Add file → Create new file → llámalo LICENSE → "Choose a license template". -->
Distribuido bajo la licencia MIT. Consulta el archivo `LICENSE` para más detalles.
