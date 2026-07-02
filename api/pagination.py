"""
Paginación personalizada para la API de Biblioteca.

Clases:
    - StandardResultsSetPagination: paginación estándar con metadata enriquecida
    - LargeResultsSetPagination: para datasets grandes (uso administrativo)
"""

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
import math


class StandardResultsSetPagination(PageNumberPagination):
    """
    Paginación estándar con respuesta enriquecida.

    Query params:
        - page: número de página (default: 1)
        - page_size: tamaño de página (default: 10, max: 100)

    Ejemplo:
        GET /api/v1/books/?page=2&page_size=20
    """

    page_size            = 10
    page_size_query_param = 'page_size'
    max_page_size        = 100
    page_query_param     = 'page'

    def get_paginated_response(self, data):
        """Respuesta enriquecida con metadata de navegación."""
        total_pages = math.ceil(self.page.paginator.count / self.get_page_size(self.request))
        return Response({
            'pagination': {
                'count':       self.page.paginator.count,
                'total_pages': total_pages,
                'page_size':   self.get_page_size(self.request),
                'current_page': self.page.number,
                'next':        self.get_next_link(),
                'previous':    self.get_previous_link(),
            },
            'results': data,
        })

    def get_paginated_response_schema(self, schema):
        """Esquema OpenAPI para la respuesta paginada."""
        return {
            'type': 'object',
            'properties': {
                'pagination': {
                    'type': 'object',
                    'properties': {
                        'count':        {'type': 'integer', 'example': 150},
                        'total_pages':  {'type': 'integer', 'example': 15},
                        'page_size':    {'type': 'integer', 'example': 10},
                        'current_page': {'type': 'integer', 'example': 2},
                        'next':         {'type': 'string',  'nullable': True, 'example': 'http://localhost:8000/api/v1/books/?page=3'},
                        'previous':     {'type': 'string',  'nullable': True, 'example': 'http://localhost:8000/api/v1/books/?page=1'},
                    },
                },
                'results': schema,
            },
        }


class LargeResultsSetPagination(PageNumberPagination):
    """
    Paginación para datasets grandes (uso administrativo).
    Mayor page_size pero mismo límite de seguridad.
    """

    page_size            = 50
    page_size_query_param = 'page_size'
    max_page_size        = 500
