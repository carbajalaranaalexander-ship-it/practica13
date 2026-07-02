"""
URL configuration para la API de Biblioteca.

DefaultRouter genera automáticamente las siguientes rutas para cada ViewSet:
    GET    /resources/           → list
    POST   /resources/           → create
    GET    /resources/{pk}/      → retrieve
    PUT    /resources/{pk}/      → update
    PATCH  /resources/{pk}/      → partial_update
    DELETE /resources/{pk}/      → destroy

Rutas adicionales generadas por @action:
    POST /books/{pk}/mark_as_sold_out/
    GET  /books/featured/
"""

from rest_framework.routers import DefaultRouter
from .views import AuthorViewSet, CategoryViewSet, BookViewSet

# DefaultRouter mantiene DRY: genera todas las rutas estándar automáticamente
router = DefaultRouter()
router.register(r'authors',    AuthorViewSet,   basename='author')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'books',      BookViewSet,     basename='book')

urlpatterns = router.urls
