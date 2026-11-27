from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, Q, Sum
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from .forms import BookForm
from .models import Author, Book, Tag


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Require an authenticated user with staff privileges."""

    def test_func(self) -> bool:
        return self.request.user.is_staff

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("Staff privileges are required to manage the catalogue.")


class BookListView(ListView):
    """Paginated public catalogue with search and tag filtering."""

    model = Book
    template_name = "catalog/book_list.html"
    context_object_name = "books"
    paginate_by = 6

    def get_queryset(self):
        queryset = (
            Book.objects.published()
            .select_related("author")
            .prefetch_related("tags")
        )
        search_query = self.request.GET.get("q", "").strip()
        if search_query:
            queryset = queryset.search(search_query)

        tag_slug = self.request.GET.get("tag", "").strip()
        if tag_slug:
            queryset = queryset.filter(tags__slug=tag_slug).distinct()

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_query"] = self.request.GET.get("q", "").strip()
        context["active_tag"] = self.request.GET.get("tag", "").strip()
        context["tags"] = Tag.objects.annotate(
            published_count=Count(
                "books",
                filter=Q(books__status=Book.Status.PUBLISHED),
                distinct=True,
            )
        ).order_by("name")
        return context


class BookDetailView(DetailView):
    """Public detail page for a published book (drafts return 404)."""

    model = Book
    template_name = "catalog/book_detail.html"
    context_object_name = "book"

    def get_queryset(self):
        return (
            Book.objects.published()
            .select_related("author")
            .prefetch_related("tags")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_books"] = (
            Book.objects.published()
            .filter(author=self.object.author)
            .exclude(pk=self.object.pk)
            .select_related("author")[:3]
        )
        return context


class AuthorDetailView(DetailView):
    """Public author page listing that author's published books."""

    model = Author
    template_name = "catalog/author_detail.html"
    context_object_name = "author"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["books"] = (
            self.object.books.published()
            .select_related("author")
            .prefetch_related("tags")
        )
        return context


class StatisticsView(TemplateView):
    """Catalogue statistics using ORM annotations."""

    template_name = "catalog/statistics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        published_filter = Q(books__status=Book.Status.PUBLISHED)

        tag_stats = (
            Tag.objects.annotate(
                book_count=Count("books", filter=published_filter, distinct=True)
            )
            .order_by("-book_count", "name")
        )
        author_stats = (
            Author.objects.annotate(
                book_count=Count("books", filter=published_filter, distinct=True),
                avg_price=Avg("books__price", filter=published_filter),
            )
            .order_by("name")
        )

        published_books = Book.objects.published()
        aggregates = published_books.aggregate(
            total_books=Count("id"),
            total_stock=Sum("stock"),
            overall_avg_price=Avg("price"),
        )

        context.update(
            {
                "tag_stats": tag_stats,
                "author_stats": author_stats,
                "total_books": aggregates["total_books"] or 0,
                "total_stock": aggregates["total_stock"] or 0,
                "overall_avg_price": aggregates["overall_avg_price"],
                "total_authors": Author.objects.count(),
                "total_tags": Tag.objects.count(),
            }
        )
        return context


class BookCreateView(StaffRequiredMixin, CreateView):
    """Staff-only view to create a new book."""

    model = Book
    form_class = BookForm
    template_name = "catalog/book_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'"{self.object.title}" has been added to the catalogue.')
        return response

    def get_success_url(self) -> str:
        if self.object.status == Book.Status.PUBLISHED:
            return self.object.get_absolute_url()
        return reverse("catalog:book_list")


class BookUpdateView(StaffRequiredMixin, UpdateView):
    """Staff-only view to edit an existing book."""

    model = Book
    form_class = BookForm
    template_name = "catalog/book_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'"{self.object.title}" has been updated.')
        return response

    def get_success_url(self) -> str:
        if self.object.status == Book.Status.PUBLISHED:
            return self.object.get_absolute_url()
        return reverse("catalog:book_list")
