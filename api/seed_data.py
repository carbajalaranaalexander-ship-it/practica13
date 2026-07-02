"""
Script de datos de prueba para la API de Biblioteca.
Crea autores, categorías y libros de ejemplo para facilitar las pruebas.

Uso:
    python manage.py shell < api/seed_data.py
    # o desde Django shell:
    # exec(open('api/seed_data.py').read())
"""

from api.models import Author, Category, Book
from datetime import date
from decimal import Decimal

print("🌱 Iniciando carga de datos de prueba...")

# ── Categorías ──────────────────────────────────────────────────────────────
cats = {}
for name, desc in [
    ("Programación",   "Libros de desarrollo de software y programación"),
    ("Ciencia Ficción", "Exploración del futuro y tecnología"),
    ("Arquitectura Software", "Patrones, diseño y arquitectura de sistemas"),
    ("Machine Learning", "Inteligencia artificial y aprendizaje automático"),
    ("Base de Datos",  "SQL, NoSQL y modelado de datos"),
]:
    cat, _ = Category.objects.get_or_create(name=name, defaults={'description': desc})
    cats[name] = cat
print(f"  ✓ {Category.objects.count()} categorías creadas")

# ── Autores ──────────────────────────────────────────────────────────────────
authors_data = [
    {"name": "Robert C. Martin",   "bio": "Autor de Clean Code y Clean Architecture. Pionero de SOLID.",   "website": "https://cleancoder.com"},
    {"name": "Martin Fowler",      "bio": "Autor de Refactoring y Patterns of Enterprise Application Architecture.", "website": "https://martinfowler.com"},
    {"name": "Andrew Ng",          "bio": "Pionero de machine learning y cofundador de Coursera.", "website": "https://andrewng.org"},
    {"name": "Eric Evans",         "bio": "Creador del concepto Domain-Driven Design (DDD).", "website": ""},
    {"name": "Andrej Karpathy",    "bio": "Ex Director de IA en Tesla, investigador de OpenAI.", "website": "https://karpathy.ai"},
]
authors = {}
for a in authors_data:
    author, _ = Author.objects.get_or_create(name=a["name"], defaults={"bio": a["bio"], "website": a["website"]})
    authors[a["name"]] = author
print(f"  ✓ {Author.objects.count()} autores creados")

# ── Libros ──────────────────────────────────────────────────────────────────
books_data = [
    {
        "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
        "isbn": "9780132350884",
        "author": "Robert C. Martin",
        "categories": ["Programación", "Arquitectura Software"],
        "synopsis": "Guía esencial para escribir código limpio, mantenible y profesional.",
        "published_date": date(2008, 8, 1),
        "price": Decimal("45.99"),
        "stock": 25,
        "status": "available",
    },
    {
        "title": "Clean Architecture",
        "isbn": "9780134494166",
        "author": "Robert C. Martin",
        "categories": ["Arquitectura Software"],
        "synopsis": "Principios y patrones para construir arquitecturas de software robustas.",
        "published_date": date(2017, 9, 20),
        "price": Decimal("49.99"),
        "stock": 18,
        "status": "available",
    },
    {
        "title": "Refactoring: Improving the Design of Existing Code",
        "isbn": "9780201485677",
        "author": "Martin Fowler",
        "categories": ["Programación", "Arquitectura Software"],
        "synopsis": "Técnicas disciplinadas para reestructurar código existente sin cambiar su comportamiento.",
        "published_date": date(1999, 7, 8),
        "price": Decimal("55.00"),
        "stock": 0,
        "status": "sold_out",
    },
    {
        "title": "Machine Learning Yearning",
        "isbn": "9780000000000",
        "author": "Andrew Ng",
        "categories": ["Machine Learning"],
        "synopsis": "Guía técnica para estructurar proyectos de machine learning.",
        "published_date": date(2018, 1, 1),
        "price": Decimal("29.99"),
        "stock": 50,
        "status": "available",
    },
    {
        "title": "Domain-Driven Design",
        "isbn": "9780321125217",
        "author": "Eric Evans",
        "categories": ["Arquitectura Software"],
        "synopsis": "Tackling complexity in the heart of software.",
        "published_date": date(2003, 8, 30),
        "price": Decimal("60.00"),
        "stock": 3,
        "status": "available",
    },
    {
        "title": "Designing Data-Intensive Applications",
        "isbn": "9781491903094",
        "author": "Martin Fowler",
        "categories": ["Base de Datos", "Arquitectura Software"],
        "synopsis": "Los principios detrás de sistemas de datos confiables, escalables y mantenibles.",
        "published_date": date(2017, 4, 2),
        "price": Decimal("59.99"),
        "stock": 12,
        "status": "available",
    },
    {
        "title": "Deep Learning",
        "isbn": "9780262035613",
        "author": "Andrew Ng",
        "categories": ["Machine Learning"],
        "synopsis": "Introducción completa al deep learning con aplicaciones prácticas.",
        "published_date": date(2016, 11, 18),
        "price": Decimal("75.00"),
        "stock": 8,
        "status": "available",
    },
    {
        "title": "Neural Networks: Zero to Hero",
        "isbn": "9780000000001",
        "author": "Andrej Karpathy",
        "categories": ["Machine Learning", "Programación"],
        "synopsis": "Construye redes neuronales desde cero en Python.",
        "published_date": date(2023, 3, 15),
        "price": Decimal("39.99"),
        "stock": 0,
        "status": "coming_soon",
    },
]

for b in books_data:
    book, created = Book.objects.get_or_create(
        isbn=b["isbn"],
        defaults={
            "title":          b["title"],
            "author":         authors[b["author"]],
            "synopsis":       b["synopsis"],
            "published_date": b["published_date"],
            "price":          b["price"],
            "stock":          b["stock"],
            "status":         b["status"],
        }
    )
    if created:
        book.categories.set([cats[c] for c in b["categories"]])
        book.save()

print(f"  ✓ {Book.objects.count()} libros creados")
print("\n✅ Datos de prueba cargados exitosamente.")
print("\n📖 Endpoints disponibles:")
print("   http://localhost:8000/api/v1/books/")
print("   http://localhost:8000/api/v1/authors/")
print("   http://localhost:8000/api/v1/categories/")
print("   http://localhost:8000/api/docs/")
