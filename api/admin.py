"""
Configuración del Django Admin para la API de Biblioteca.
Registro con ModelAdmin personalizado para mejor experiencia administrativa.
"""

from django.contrib import admin
from .models import Author, Category, Book


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display  = ('name', 'birth_date', 'website', 'created_at')
    search_fields = ('name', 'bio')
    ordering      = ('name',)
    readonly_fields = ('created_at',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display   = ('title', 'author', 'isbn', 'price', 'stock', 'status', 'published_date')
    list_filter    = ('status', 'categories', 'published_date')
    search_fields  = ('title', 'isbn', 'author__name')
    ordering       = ('-created_at',)
    filter_horizontal = ('categories',)
    readonly_fields = ('created_at', 'updated_at')
    list_editable  = ('price', 'stock', 'status')
    fieldsets = (
        ('Información principal', {
            'fields': ('title', 'isbn', 'author', 'categories', 'synopsis', 'cover_image'),
        }),
        ('Comercial', {
            'fields': ('price', 'stock', 'status', 'published_date'),
        }),
        ('Auditoría', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
