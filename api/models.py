"""
Modelos de la API de Biblioteca.

Modelos:
    - Author: Autor de libros
    - Category: Categoría/Género literario
    - Book: Libro con relaciones a Author y Category
"""

from django.db import models
from django.utils.text import slugify


class Author(models.Model):
    """Representa un autor de libros."""

    name = models.CharField(
        max_length=200,
        verbose_name='Nombre completo'
    )
    bio = models.TextField(
        blank=True,
        verbose_name='Biografía'
    )
    birth_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Fecha de nacimiento'
    )
    website = models.URLField(
        blank=True,
        verbose_name='Sitio web'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de registro'
    )

    class Meta:
        verbose_name = 'Autor'
        verbose_name_plural = 'Autores'
        ordering = ['name']

    def __str__(self):
        return self.name


class Category(models.Model):
    """Representa una categoría o género literario."""

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nombre'
    )
    slug = models.SlugField(
        max_length=100,
        unique=True,
        blank=True,
        verbose_name='Slug (URL)'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['name']

    def save(self, *args, **kwargs):
        """Auto-genera el slug a partir del nombre."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Book(models.Model):
    """Representa un libro en el sistema de biblioteca."""

    class Status(models.TextChoices):
        AVAILABLE  = 'available',  'Disponible'
        SOLD_OUT   = 'sold_out',   'Agotado'
        COMING_SOON = 'coming_soon', 'Próximamente'
        DISCONTINUED = 'discontinued', 'Descontinuado'

    title = models.CharField(
        max_length=300,
        verbose_name='Título'
    )
    isbn = models.CharField(
        max_length=13,
        unique=True,
        verbose_name='ISBN'
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.PROTECT,
        related_name='books',
        verbose_name='Autor'
    )
    categories = models.ManyToManyField(
        Category,
        blank=True,
        related_name='books',
        verbose_name='Categorías'
    )
    synopsis = models.TextField(
        blank=True,
        verbose_name='Sinopsis'
    )
    published_date = models.DateField(
        verbose_name='Fecha de publicación'
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name='Precio (USD)'
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Stock disponible'
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        verbose_name='Estado'
    )
    cover_image = models.ImageField(
        upload_to='covers/',
        null=True,
        blank=True,
        verbose_name='Imagen de portada'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de creación'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última actualización'
    )

    class Meta:
        verbose_name = 'Libro'
        verbose_name_plural = 'Libros'
        ordering = ['-created_at']
        indexes = [
            # Índices para campos usados frecuentemente en filtros
            models.Index(fields=['status'],        name='idx_book_status'),
            models.Index(fields=['author'],        name='idx_book_author'),
            models.Index(fields=['published_date'], name='idx_book_pub_date'),
            models.Index(fields=['price'],         name='idx_book_price'),
        ]

    def __str__(self):
        return f'{self.title} — {self.author.name}'
