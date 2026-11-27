from decimal import Decimal

from django.db import models
from django.db.models import Q
from django.urls import reverse


class Author(models.Model):
    """Represents a book author in the library catalogue."""

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    bio = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("catalog:author_detail", kwargs={"slug": self.slug})


class Tag(models.Model):
    """Subject or genre tag for categorizing books."""

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=70, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class BookQuerySet(models.QuerySet):
    """Custom QuerySet providing domain-specific filters for books."""

    def published(self):
        """Return only books with published status."""
        return self.filter(status=Book.Status.PUBLISHED)

    def search(self, text: str):
        """Filter books whose title or author name matches the search text."""
        query = (text or "").strip()
        if not query:
            return self
        return self.filter(Q(title__icontains=query) | Q(author__name__icontains=query))


class Book(models.Model):
    """Represents a book entry in the library catalogue."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="books",
    )
    tags = models.ManyToManyField(Tag, related_name="books", blank=True)
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    published_at = models.DateField(null=True, blank=True)
    stock = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at", "title"]
        constraints = [
            models.CheckConstraint(
                condition=Q(price__gte=0),
                name="book_price_non_negative",
            ),
            models.CheckConstraint(
                condition=Q(stock__gte=0),
                name="book_stock_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        return reverse("catalog:book_detail", kwargs={"slug": self.slug})
