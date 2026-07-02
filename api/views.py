"""
ViewSets de la API de Biblioteca.

Principios aplicados:
    - Vistas delgadas: lógica de negocio en serializers, filtros en filter_backends
    - get_serializer_class(): selecciona serializer según la acción (DRY, sin duplicación)
    - @action: endpoints custom sin romper la semántica REST
    - Permisos globales desde settings; se sobrescriben solo si es necesario
    - Queryset optimizado: select_related / prefetch_related para evitar N+1 queries

Mapeo HTTP ↔ métodos ModelViewSet:
    GET    /resources/        → list()
    POST   /resources/        → create()
    GET    /resources/{id}/   → retrieve()
    PUT    /resources/{id}/   → update()
    PATCH  /resources/{id}/   → partial_update()
    DELETE /resources/{id}/   → destroy()
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import Author, Category, Book
from .serializers import (
    AuthorSerializer,
    CategorySerializer,
    BookListSerializer,
    BookDetailSerializer,
    BookCreateUpdateSerializer,
)
from .filters import BookFilter
from .pagination import StandardResultsSetPagination, LargeResultsSetPagination
from .throttling import BurstRateThrottle, SustainedRateThrottle


# ═══════════════════════════════════════════════════════════════════════════════
# AUTHOR VIEWSET
# ═══════════════════════════════════════════════════════════════════════════════

@extend_schema_view(
    list=extend_schema(
        summary='Listar autores',
        description='Retorna lista paginada de autores. Filtrable por nombre (search).',
        tags=['authors'],
    ),
    retrieve=extend_schema(
        summary='Detalle de autor',
        description='Retorna los datos completos de un autor, incluyendo su URL HATEOAS.',
        tags=['authors'],
    ),
    create=extend_schema(summary='Crear autor', tags=['authors']),
    update=extend_schema(summary='Actualizar autor (completo)', tags=['authors']),
    partial_update=extend_schema(summary='Actualizar autor (parcial)', tags=['authors']),
    destroy=extend_schema(summary='Eliminar autor', tags=['authors']),
)
class AuthorViewSet(viewsets.ModelViewSet):
    """
    CRUD completo para autores.
    HyperlinkedModelSerializer incluye campo 'url' para HATEOAS.
    """

    queryset         = Author.objects.all()
    serializer_class = AuthorSerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['name', 'bio']
    ordering_fields  = ['name', 'created_at']
    ordering         = ['name']


# ═══════════════════════════════════════════════════════════════════════════════
# CATEGORY VIEWSET
# ═══════════════════════════════════════════════════════════════════════════════

@extend_schema_view(
    list=extend_schema(
        summary='Listar categorías',
        description='Retorna todas las categorías disponibles.',
        tags=['categories'],
    ),
    retrieve=extend_schema(summary='Detalle de categoría', tags=['categories']),
    create=extend_schema(summary='Crear categoría', tags=['categories']),
    update=extend_schema(summary='Actualizar categoría (completo)', tags=['categories']),
    partial_update=extend_schema(summary='Actualizar categoría (parcial)', tags=['categories']),
    destroy=extend_schema(summary='Eliminar categoría', tags=['categories']),
)
class CategoryViewSet(viewsets.ModelViewSet):
    """CRUD completo para categorías literarias."""

    queryset         = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['name', 'description']
    ordering_fields  = ['name']
    ordering         = ['name']
    # Las categorías no requieren paginación (dataset pequeño)
    pagination_class = None


# ═══════════════════════════════════════════════════════════════════════════════
# BOOK VIEWSET
# ═══════════════════════════════════════════════════════════════════════════════

@extend_schema_view(
    list=extend_schema(
        summary='Listar libros',
        description=(
            'Retorna lista paginada de libros con representación compacta.\n\n'
            '**Filtros disponibles**: `status`, `author`, `price_min`, `price_max`, '
            '`year`, `categories` (slug), `in_stock`\n\n'
            '**Búsqueda de texto**: `?search=python` (título, ISBN, sinopsis)\n\n'
            '**Ordenamiento**: `?ordering=-price` (prefijo `-` para descendente)\n\n'
            '**Paginación**: `?page=2&page_size=20`'
        ),
        tags=['books'],
        parameters=[
            OpenApiParameter('status',    OpenApiTypes.STR,  description='Estado del libro (available, sold_out, coming_soon, discontinued)'),
            OpenApiParameter('author',    OpenApiTypes.INT,  description='ID del autor'),
            OpenApiParameter('price_min', OpenApiTypes.FLOAT, description='Precio mínimo'),
            OpenApiParameter('price_max', OpenApiTypes.FLOAT, description='Precio máximo'),
            OpenApiParameter('year',      OpenApiTypes.INT,  description='Año de publicación'),
            OpenApiParameter('categories', OpenApiTypes.STR, description='Slug de categoría'),
            OpenApiParameter('in_stock',  OpenApiTypes.BOOL, description='Solo libros con stock > 0'),
        ],
    ),
    retrieve=extend_schema(
        summary='Detalle de libro',
        description='Retorna datos completos con autor y categorías anidados, más enlaces HATEOAS.',
        tags=['books'],
    ),
    create=extend_schema(
        summary='Crear libro',
        description='Crea un nuevo libro. Valida precio > 0, ISBN y fecha de publicación.',
        tags=['books'],
    ),
    update=extend_schema(summary='Actualizar libro (completo)', tags=['books']),
    partial_update=extend_schema(summary='Actualizar libro (parcial)', tags=['books']),
    destroy=extend_schema(summary='Eliminar libro', tags=['books']),
)
class BookViewSet(viewsets.ModelViewSet):
    """
    ViewSet completo para Libros.

    Selección dinámica de serializer:
        - list:          BookListSerializer  (compacto, alto rendimiento)
        - retrieve:      BookDetailSerializer (completo, con relaciones + HATEOAS)
        - create/update: BookCreateUpdateSerializer (con validación de negocio)
    """

    queryset = Book.objects.select_related('author').prefetch_related('categories').all()

    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class  = BookFilter
    search_fields    = ['title', 'isbn', 'synopsis', 'author__name']
    ordering_fields  = ['title', 'price', 'stock', 'published_date', 'created_at']
    ordering         = ['-created_at']
    pagination_class = StandardResultsSetPagination

    def get_serializer_class(self):
        """
        Selecciona el serializer apropiado según la acción HTTP.
        Principio: vistas delgadas — la lógica de representación en el serializer.
        """
        if self.action == 'retrieve':
            return BookDetailSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return BookCreateUpdateSerializer
        return BookListSerializer  # list, featured, etc.

    # ── Actions custom ────────────────────────────────────────────────────────

    @extend_schema(
        summary='Marcar libro como agotado',
        description=(
            'Acción custom que cambia el estado del libro a "sold_out" '
            'y establece el stock en 0. Solo usuarios autenticados.'
        ),
        tags=['books'],
        responses={200: BookDetailSerializer},
    )
    @action(
        detail=True,
        methods=['post'],
        url_path='mark_as_sold_out',
        permission_classes=[IsAdminUser],
        throttle_classes=[BurstRateThrottle],
    )
    def mark_as_sold_out(self, request, pk=None):
        """
        Marca un libro como agotado.
        Acción detail=True → opera sobre un libro específico.
        """
        book = self.get_object()
        book.status = Book.Status.SOLD_OUT
        book.stock  = 0
        book.save(update_fields=['status', 'stock', 'updated_at'])

        serializer = BookDetailSerializer(book, context={'request': request})
        return Response(
            {
                'message': f'"{book.title}" marcado como agotado.',
                'book': serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        summary='Libros destacados',
        description='Retorna libros con stock > 10 y estado "available". Sin autenticación requerida.',
        tags=['books'],
        responses={200: BookListSerializer(many=True)},
    )
    @action(
        detail=False,
        methods=['get'],
        url_path='featured',
        permission_classes=[AllowAny],
        throttle_classes=[SustainedRateThrottle],
    )
    def featured(self, request):
        """
        Lista libros destacados: disponibles con stock > 10.
        Acción detail=False → opera sobre la colección.
        """
        featured_books = self.get_queryset().filter(
            status=Book.Status.AVAILABLE,
            stock__gt=10,
        )

        page = self.paginate_queryset(featured_books)
        if page is not None:
            serializer = BookListSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)

        serializer = BookListSerializer(featured_books, many=True, context={'request': request})
        return Response(serializer.data)
