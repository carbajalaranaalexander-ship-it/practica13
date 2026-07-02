# Biblioteca API — RESTful Production-Ready con Django REST Framework

API RESTful completa implementando principios REST, HATEOAS básico, serialización avanzada, paginación, filtrado, throttling, CORS/CSRF y documentación OpenAPI automática.

## 📦 Stack Tecnológico

| Librería | Versión | Propósito |
|---|---|---|
| Django | 5.1.4 | Framework web |
| djangorestframework | 3.15.2 | API REST |
| django-cors-headers | 4.6.0 | CORS middleware |
| drf-spectacular | 0.28.0 | OpenAPI/Swagger |
| django-filter | 24.3 | Filtrado avanzado |
| Pillow | 11.1.0 | Imágenes de portada |

---

## 🚀 Setup Rápido

```powershell
# 1. Clonar / abrir en c:\practica13
# 2. Activar entorno virtual
.\venv\Scripts\Activate.ps1

# 3. Las dependencias ya están instaladas. Si es instalación nueva:
pip install -r requirements.txt

# 4. Aplicar migraciones
python manage.py migrate

# 5. Cargar datos de prueba
python manage.py shell -c "exec(open('api/seed_data.py').read())"

# 6. Crear superusuario (si no existe)
python manage.py createsuperuser

# 7. Iniciar servidor
python manage.py runserver
```

---

## 🗺️ Mapa de Endpoints

### API v1 — `/api/v1/`

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/v1/books/` | Listar libros (paginado + filtrable) | No |
| `POST` | `/api/v1/books/` | Crear libro | ✅ |
| `GET` | `/api/v1/books/{id}/` | Detalle con HATEOAS | No |
| `PUT` | `/api/v1/books/{id}/` | Actualizar completo | ✅ |
| `PATCH` | `/api/v1/books/{id}/` | Actualizar parcial | ✅ |
| `DELETE` | `/api/v1/books/{id}/` | Eliminar | ✅ |
| `POST` | `/api/v1/books/{id}/mark_as_sold_out/` | Marcar agotado | Admin |
| `GET` | `/api/v1/books/featured/` | Libros destacados | No |
| `GET` | `/api/v1/authors/` | Listar autores (HATEOAS url) | No |
| `GET` | `/api/v1/categories/` | Listar categorías | No |

### Documentación

| Endpoint | Descripción |
|----------|-------------|
| `GET /api/docs/` | **Swagger UI** interactivo |
| `GET /api/redoc/` | ReDoc (documentación elegante) |
| `GET /api/schema/` | Esquema OpenAPI 3.0 (YAML) |

---

## 🔍 Filtros y Query Parameters

### Libros — `/api/v1/books/`

```
# Por estado
GET /api/v1/books/?status=available
GET /api/v1/books/?status=sold_out

# Por autor (ID)
GET /api/v1/books/?author=1

# Por rango de precio
GET /api/v1/books/?price_min=10&price_max=50

# Por año de publicación
GET /api/v1/books/?year=2023

# Por categoría (slug)
GET /api/v1/books/?categories=programacion

# Solo con stock disponible
GET /api/v1/books/?in_stock=true

# Búsqueda de texto libre (título, ISBN, sinopsis, autor)
GET /api/v1/books/?search=clean+code

# Ordenamiento (prefijo - para descendente)
GET /api/v1/books/?ordering=-price
GET /api/v1/books/?ordering=published_date

# Paginación
GET /api/v1/books/?page=2&page_size=20

# Combinados
GET /api/v1/books/?status=available&categories=programacion&ordering=-price&page=1
```

---

## 📄 Estructura de Respuesta Paginada

```json
{
  "pagination": {
    "count": 150,
    "total_pages": 15,
    "page_size": 10,
    "current_page": 2,
    "next": "http://localhost:8000/api/v1/books/?page=3",
    "previous": "http://localhost:8000/api/v1/books/?page=1"
  },
  "results": [...]
}
```

## 🔗 Respuesta HATEOAS (Book Detail)

```json
{
  "id": 1,
  "title": "Clean Code",
  ...
  "links": {
    "self":          "http://localhost:8000/api/v1/books/1/",
    "author":        "http://localhost:8000/api/v1/authors/1/",
    "collection":    "http://localhost:8000/api/v1/books/",
    "mark_sold_out": "http://localhost:8000/api/v1/books/1/mark_as_sold_out/"
  }
}
```

---

## 🧪 Pruebas con cURL

```powershell
# Listar libros disponibles ordenados por precio descendente
curl "http://localhost:8000/api/v1/books/?status=available&ordering=-price"

# Buscar libros de "clean"
curl "http://localhost:8000/api/v1/books/?search=clean"

# Filtrar por rango de precio
curl "http://localhost:8000/api/v1/books/?price_min=30&price_max=60"

# Libros destacados (stock > 10)
curl "http://localhost:8000/api/v1/books/featured/"

# Detalle con HATEOAS
curl "http://localhost:8000/api/v1/books/1/"

# Crear libro (autenticado)
curl -X POST "http://localhost:8000/api/v1/books/" \
  -H "Content-Type: application/json" \
  -u admin:admin \
  -d '{
    "title": "The Pragmatic Programmer",
    "isbn": "9780201616224",
    "author": 2,
    "published_date": "1999-10-30",
    "price": "44.99",
    "stock": 15,
    "status": "available"
  }'

# Actualización parcial (PATCH)
curl -X PATCH "http://localhost:8000/api/v1/books/1/" \
  -H "Content-Type: application/json" \
  -u admin:admin \
  -d '{"stock": 30}'

# Marcar como agotado (requiere admin)
curl -X POST "http://localhost:8000/api/v1/books/1/mark_as_sold_out/" \
  -u admin:admin

# Test CORS preflight
curl -X OPTIONS "http://localhost:8000/api/v1/books/" \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: GET" \
  -v

# Test throttling (ejecutar varias veces rápido)
for ($i=1; $i -le 5; $i++) {
  curl -s -o $null -w "%{http_code}`n" "http://localhost:8000/api/v1/books/"
}
```

---

## ⚡ Principios REST Aplicados

| Principio | Implementación |
|-----------|---------------|
| **Stateless** | Sin estado de sesión en la API; cada request es autosuficiente |
| **Cacheable** | Respuestas GET son cacheables por naturaleza |
| **Layered System** | CORS middleware como capa separada de la lógica API |
| **Uniform Interface** | Verbos HTTP estándar + URLs consistentes |
| **HATEOAS** | `links` en detalle de Book, `url` en Author |
| **Client-Server** | SPA/cliente completamente desacoplado del servidor |

## 🛡️ Throttling

| Clase | Scope | Límite | Aplica a |
|-------|-------|--------|----------|
| `BurstRateThrottle` | `burst` | 60/min | Usuarios auth |
| `SustainedRateThrottle` | `sustained` | 1000/day | Usuarios auth |
| `AnonBurstRateThrottle` | `anon` | 100/day | Anónimos |

Cuando se excede el límite: **HTTP 429 Too Many Requests** con header `Retry-After`.

## 🌐 CORS/CSRF

- **CORS**: gestionado por `django-cors-headers` con orígenes explícitos en `settings.CORS_ALLOWED_ORIGINS`
- **CSRF**: activo globalmente; para SPA enviar header `X-CSRFToken` en mutaciones
- **Preflight OPTIONS**: manejado automáticamente por `CorsMiddleware`

---

## 📁 Estructura del Proyecto

```
c:\practica13\
├── venv/                     # Entorno virtual
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3                # Base de datos SQLite
├── biblioteca/               # Config Django
│   ├── settings.py           # Config central: DRF, CORS, Throttling, Spectacular
│   └── urls.py               # Rutas raíz + docs
└── api/                      # App principal
    ├── models.py             # Author, Category, Book
    ├── serializers.py        # List/Detail/CreateUpdate + HATEOAS
    ├── views.py              # ModelViewSets + @action
    ├── filters.py            # BookFilter (DjangoFilterBackend)
    ├── pagination.py         # StandardResultsSetPagination
    ├── throttling.py         # Burst + Sustained throttles
    ├── urls.py               # DefaultRouter
    ├── admin.py              # Django Admin
    └── seed_data.py          # Datos de prueba
```
