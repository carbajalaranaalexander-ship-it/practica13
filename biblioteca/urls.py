"""
URL configuration principal del proyecto Biblioteca.

Estructura de URLs:
    /admin/             → Django Admin
    /api/v1/            → API REST (ViewSets via Router)
    /api/v1/authors/    → AuthorViewSet
    /api/v1/categories/ → CategoryViewSet
    /api/v1/books/      → BookViewSet
    /api/schema/        → Esquema OpenAPI 3.0 (descarga YAML/JSON)
    /api/docs/          → Swagger UI (interactivo)
    /api/redoc/         → ReDoc UI (documentación elegante)

FASE 5 — CORS y CSRF:
    - CorsMiddleware en settings.py gestiona las cabeceras CORS automáticamente
    - El preflight OPTIONS lo maneja django-cors-headers transparentemente
    - CSRF activo globalmente; los endpoints públicos (AllowAny) no requieren token
    - Para SPA/AJAX: enviar X-CSRFToken header en mutaciones (POST/PUT/DELETE)
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # ── Django Admin ─────────────────────────────────────────────────────────
    path('admin/', admin.site.urls),

    # ── API v1 ───────────────────────────────────────────────────────────────
    path('api/v1/', include('api.urls')),

    # ── Autenticación vía Browsable API ──────────────────────────────────────
    path('api-auth/', include('rest_framework.urls')),

    # ── Documentación OpenAPI / Swagger (FASE 5) ──────────────────────────────
    # /api/schema/ → descarga el esquema YAML/JSON (máquina-legible)
    path(
        'api/schema/',
        SpectacularAPIView.as_view(),
        name='schema',
    ),
    # /api/docs/ → Swagger UI interactivo (pruebas desde el navegador)
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui',
    ),
    # /api/redoc/ → ReDoc (documentación legible, estilo profesional)
    path(
        'api/redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc',
    ),
]

# Servir archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
