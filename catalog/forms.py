from decimal import Decimal

from django import forms
from django.utils.text import slugify

from .models import Book


class BookForm(forms.ModelForm):
    """ModelForm for creating and editing books with business validation."""

    class Meta:
        model = Book
        fields = [
            "title",
            "slug",
            "author",
            "tags",
            "price",
            "status",
            "published_at",
            "stock",
            "description",
        ]
        widgets = {
            "published_at": forms.DateInput(attrs={"type": "date"}),
            "tags": forms.CheckboxSelectMultiple(),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False
        self.fields["slug"].help_text = "Leave blank to generate automatically from the title."
        self.fields["price"].label = "Price (INR)"
        self.fields["price"].widget.attrs.update({"step": "0.01", "min": "0"})
        self.fields["stock"].widget.attrs.update({"min": "0"})

    def clean_slug(self):
        slug = (self.cleaned_data.get("slug") or "").strip()
        title = (self.cleaned_data.get("title") or "").strip()
        if not slug and title:
            slug = slugify(title)
        if not slug:
            raise forms.ValidationError("Please provide a valid slug or title.")
        qs = Book.objects.filter(slug=slug)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("A book with this slug already exists.")
        return slug

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get("status")
        price = cleaned_data.get("price")

        if price is not None and price < Decimal("0.00"):
            self.add_error("price", "Price cannot be negative.")

        if status == Book.Status.PUBLISHED and (price is None or price <= Decimal("0.00")):
            self.add_error("price", "Published books must have a price above zero.")

        return cleaned_data

