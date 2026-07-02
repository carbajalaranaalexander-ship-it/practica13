"""
Serializers avanzados para la API de Biblioteca.

Principios aplicados:
    - HATEOAS: HyperlinkedModelSerializer en Author para navegación por URL
    - Campos read-only: id, created_at, updated_at, slug
    - Validación en serializador (NO en la vista): precio, fecha, ISBN
    - No exponer campos sensibles del sistema
    - 3 serializers por recurso: List (compacto), Detail (anidado), CreateUpdate (validación)
"""

from datetime import date
# pyrefly: ignore [missing-import]
from rest_framework import serializers
# pyrefly: ignore [missing-import]
from .models import Author, Category, Book


# ═══════════════════════════════════════════════════════════════════════════════
# AUTHOR SERIALIZERS
# ═══════════════════════════════════════════════════════════════════════════════

class AuthorSerializer(serializers.HyperlinkedModelSerializer):
    """
    Serializer HATEOAS para Author.
    Incluye campo 'url' para navegación RESTful sin documentación externa.
    """

    # SerializerMethodField: computed, siempre read-only
    book_count = serializers.SerializerMethodField(
        help_text='Número total de libros de este autor en el sistema'
    )

    class Meta:
        model  = Author
        # Campos explícitos — nunca usar exclude para evitar exponer datos no deseados
        fields = ('url', 'id', 'name', 'bio', 'birth_date', 'website', 'book_count', 'created_at')
        read_only_fields = ('id', 'created_at', 'book_count')
        extra_kwargs = {
            'url': {'view_name': 'author-detail'},
        }

    def get_book_count(self, obj):
        """Retorna el conteo de libros usando el related manager (lazy, no en memoria)."""
        return obj.books.count()


class AuthorCompactSerializer(serializers.ModelSerializer):
    """Representación compacta de Author para embeber en BookDetailSerializer."""

    class Meta:
        model  = Author
        fields = ('id', 'name', 'website')
        read_only_fields = ('id',)


# ═══════════════════════════════════════════════════════════════════════════════
# CATEGORY SERIALIZERS
# ═══════════════════════════════════════════════════════════════════════════════

class CategorySerializer(serializers.ModelSerializer):
    """Serializer completo para Category."""

    class Meta:
        model  = Category
        fields = ('id', 'name', 'slug', 'description')
        read_only_fields = ('id', 'slug')  # slug se auto-genera en el modelo


class CategoryCompactSerializer(serializers.ModelSerializer):
    """Representación compacta de Category para embeber en Book."""

    class Meta:
        model  = Category
        fields = ('id', 'name', 'slug')
        read_only_fields = ('id', 'slug')


# ═══════════════════════════════════════════════════════════════════════════════
# BOOK SERIALIZERS
# ═══════════════════════════════════════════════════════════════════════════════

class BookListSerializer(serializers.ModelSerializer):
    """
    Representación COMPACTA de Book para el endpoint list (GET /books/).
    Optimizado para listados: solo campos esenciales.
    """

    # ReadOnlyField: acceso directo a atributo del objeto relacionado (sin query extra si select_related)
    author_name = serializers.ReadOnlyField(source='author.name')

    # SerializerMethodField: valor computado en tiempo de serialización
    status_display = serializers.SerializerMethodField(
        help_text='Etiqueta legible del estado del libro'
    )

    class Meta:
        model  = Book
        fields = (
            'id', 'title', 'isbn', 'author_name', 'price',
            'stock', 'status', 'status_display', 'published_date',
        )
        read_only_fields = ('id',)

    def get_status_display(self, obj):
        return obj.get_status_display()


class BookDetailSerializer(serializers.ModelSerializer):
    """
    Representación COMPLETA de Book para el endpoint retrieve (GET /books/{id}/).
    Incluye relaciones anidadas y enlaces HATEOAS.
    """

    author     = AuthorCompactSerializer(read_only=True)
    categories = CategoryCompactSerializer(many=True, read_only=True)

    status_display = serializers.SerializerMethodField()

    # HATEOAS: enlaces a recursos relacionados para navegación sin documentación externa
    links = serializers.SerializerMethodField(
        help_text='Hipervínculos HATEOAS para navegación de la API'
    )

    class Meta:
        model  = Book
        fields = (
            'id', 'title', 'isbn', 'synopsis',
            'author', 'categories',
            'published_date', 'price', 'stock',
            'status', 'status_display',
            'cover_image',
            'created_at', 'updated_at',
            'links',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_status_display(self, obj):
        return obj.get_status_display()

    def get_links(self, obj):
        """Genera hipervínculos HATEOAS relativos al recurso actual."""
        request = self.context.get('request')
        base = request.build_absolute_uri('/') if request else ''
        base = base.rstrip('/')
        return {
            'self':       f'{base}/api/v1/books/{obj.id}/',
            'author':     f'{base}/api/v1/authors/{obj.author_id}/',
            'collection': f'{base}/api/v1/books/',
            'mark_sold_out': f'{base}/api/v1/books/{obj.id}/mark_as_sold_out/',
        }


class BookCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer para creación y actualización de Book (POST / PUT / PATCH).
    Aplica validación de negocio: precio, fecha, ISBN.
    La validación ocurre en el serializador, nunca en la vista.
    """

    # Permite recibir IDs de categorías en lugar de objetos anidados
    categories = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Category.objects.all(),
        required=False,
    )

    class Meta:
        model  = Book
        fields = (
            'id', 'title', 'isbn', 'author', 'categories', 'synopsis',
            'published_date', 'price', 'stock', 'status', 'cover_image',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    # ── Validaciones de campo individual ──────────────────────────────────────

    def validate_price(self, value):
        """El precio debe ser estrictamente positivo."""
        if value <= 0:
            raise serializers.ValidationError(
                'El precio debe ser mayor a 0.'
            )
        return value

    def validate_isbn(self, value):
        """ISBN debe tener 10 o 13 dígitos numéricos."""
        digits = value.replace('-', '').replace(' ', '')
        if not digits.isdigit() or len(digits) not in (10, 13):
            raise serializers.ValidationError(
                'El ISBN debe contener 10 o 13 dígitos numéricos.'
            )
        return digits

    def validate_stock(self, value):
        """El stock no puede ser negativo."""
        if value < 0:
            raise serializers.ValidationError(
                'El stock no puede ser un valor negativo.'
            )
        return value

    # ── Validación cruzada de campos (validate) ───────────────────────────────

    def validate(self, attrs):
        """
        Validación a nivel de objeto (cross-field).
        Pipeline DRF: data → to_internal_value() → validate_<field>() → validate() → .save()
        """
        published_date = attrs.get('published_date')

        # La fecha de publicación no puede ser futura
        if published_date and published_date > date.today():
            raise serializers.ValidationError({
                'published_date': 'La fecha de publicación no puede ser una fecha futura.'
            })

        return attrs
