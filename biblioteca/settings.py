"""
Django settings for biblioteca project.
API RESTful Production-Ready con Django REST Framework.
"""

from pathlib import Path

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent

# ─── Security ─────────────────────────────────────────────────────────────────
SECRET_KEY = 'django-insecure-practica13-biblioteca-api-key-cambia-en-produccion'
DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# ─── Aplicaciones instaladas ──────────────────────────────────────────────────
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Terceros
    'rest_framework',
    'corsheaders',
    'drf_spectacular',
    'django_filters',
    # Aplicaciones propias
    'api',
]

# ─── Middleware ───────────────────────────────────────────────────────────────
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',          # CORS: debe ir ANTES de CommonMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'biblioteca.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'biblioteca.wsgi.application'

# ─── Base de datos ────────────────────────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ─── Validación de contraseñas ────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ─── Internacionalización ─────────────────────────────────────────────────────
LANGUAGE_CODE = 'es-pe'
TIME_ZONE = 'America/Lima'
USE_I18N = True
USE_TZ = True

# ─── Archivos estáticos y media ───────────────────────────────────────────────
STATIC_URL = '/static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ═══════════════════════════════════════════════════════════════════════════════
# DJANGO REST FRAMEWORK — Configuración central
# ═══════════════════════════════════════════════════════════════════════════════
REST_FRAMEWORK = {
    # ── Autenticación ─────────────────────────────────────────────────────────
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],

    # ── Permisos globales ─────────────────────────────────────────────────────
    # Lectura pública, escritura solo autenticados.
    # Prohibido hardcodear permisos en vistas; sobrescribir solo si es necesario.
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],

    # ── Paginación ────────────────────────────────────────────────────────────
    'DEFAULT_PAGINATION_CLASS': 'api.pagination.StandardResultsSetPagination',
    'PAGE_SIZE': 10,

    # ── Filtrado ──────────────────────────────────────────────────────────────
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],

    # ── Throttling — Protección contra abuso ──────────────────────────────────
    'DEFAULT_THROTTLE_CLASSES': [
        'api.throttling.BurstRateThrottle',
        'api.throttling.SustainedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'burst':     '60/min',    # Protección de ráfagas
        'sustained': '1000/day',  # Uso sostenido diario
        'anon':      '100/day',   # Usuarios anónimos
        'user':      '1000/day',  # Usuarios autenticados
    },

    # ── Esquema OpenAPI ───────────────────────────────────────────────────────
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',

    # ── Formato de respuesta ──────────────────────────────────────────────────
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
}

# ═══════════════════════════════════════════════════════════════════════════════
# CORS — Cross-Origin Resource Sharing
# ═══════════════════════════════════════════════════════════════════════════════
# IMPORTANTE: Nunca usar CORS_ALLOW_ALL_ORIGINS=True en producción.
# Listar explícitamente los orígenes permitidos.
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',    # React / Vue dev server
    'http://localhost:5173',    # Vite dev server
    'http://127.0.0.1:5500',   # VS Code Live Server
    'http://localhost:8080',    # Otro cliente local
]

# Permitir credenciales (cookies, auth headers) desde los orígenes permitidos
CORS_ALLOW_CREDENTIALS = True

# Headers adicionales permitidos en peticiones CORS
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',     # Requerido para CSRF en SPA/AJAX
    'x-requested-with',
]

# Métodos HTTP permitidos
CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

# ═══════════════════════════════════════════════════════════════════════════════
# DRF SPECTACULAR — Configuración OpenAPI/Swagger
# ═══════════════════════════════════════════════════════════════════════════════
SPECTACULAR_SETTINGS = {
    'TITLE': 'Biblioteca API',
    'DESCRIPTION': (
        'API RESTful production-ready para gestión de biblioteca. '
        'Implementa principios REST, HATEOAS básico, paginación, filtrado, '
        'throttling y documentación OpenAPI 3.0 automática.\n\n'
        '**Autenticación**: BasicAuthentication o SessionAuthentication.\n'
        '**Throttling**: 60 req/min (burst), 1000 req/day (sustained).'
    ),
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'CONTACT': {'name': 'Equipo Biblioteca', 'email': 'api@biblioteca.com'},
    'LICENSE': {'name': 'MIT'},
    'SERVERS': [
        {'url': 'http://localhost:8000', 'description': 'Servidor de desarrollo'},
    ],
    'TAGS': [
        {'name': 'books', 'description': 'Gestión de libros'},
        {'name': 'authors', 'description': 'Gestión de autores'},
        {'name': 'categories', 'description': 'Gestión de categorías'},
    ],
    'COMPONENT_SPLIT_REQUEST': True,
    'SORT_OPERATIONS': False,
}
