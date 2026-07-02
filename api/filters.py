"""
Filtros avanzados para la API de Biblioteca usando django-filter.

BookFilter permite filtrar libros por:
    - status:      estado exacto (available, sold_out, etc.)
    - author:      ID del autor (exact)
    - price_min:   precio mínimo (mayor o igual)
    - price_max:   precio máximo (menor o igual)
    - year:        año de publicación
    - categories:  slug de la categoría
    - in_stock:    solo libros con stock > 0

NOTA: Todos los filtros operan a nivel de QuerySet (lazy evaluation).
      Nunca filtrar cargando la lista completa en memoria (list()).
      Usar índices de DB para campos de filtrado frecuente (definidos en models.Meta.indexes).
"""

import django_filters
from .models import Book


class BookFilter(django_filters.FilterSet):
    """
    FilterSet completo para el modelo Book.

    Ejemplos de uso:
        GET /api/v1/books/?status=available
        GET /api/v1/books/?price_min=10&price_max=50
        GET /api/v1/books/?year=2023
        GET /api/v1/books/?categories=ficcion&in_stock=true
        GET /api/v1/books/?author=1&ordering=-price
    """

    # Filtro por rango de precio
    price_min = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        label='Precio mínimo (≥)',
    )
    price_max = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        label='Precio máximo (≤)',
    )

    # Filtro por año de publicación
    year = django_filters.NumberFilter(
        field_name='published_date',
        lookup_expr='year',
        label='Año de publicación',
    )

    # Filtro por slug de categoría (many-to-many traversal)
    categories = django_filters.CharFilter(
        field_name='categories__slug',
        lookup_expr='exact',
        label='Slug de categoría',
    )

    # Filtro booleano: solo libros disponibles en stock
    in_stock = django_filters.BooleanFilter(
        method='filter_in_stock',
        label='Solo con stock disponible',
    )

    class Meta:
        model = Book
        fields = {
            'status': ['exact'],
            'author': ['exact'],
        }

    def filter_in_stock(self, queryset, name, value):
        """
        Filtra libros con stock > 0 si value=True,
        o libros sin stock si value=False.
        """
        if value:
            return queryset.filter(stock__gt=0)
        return queryset.filter(stock=0)
