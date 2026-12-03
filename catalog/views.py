from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, Exists, OuterRef, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import BookDeletionRequestForm, BookForm, StaffAccountForm
from .models import Author, Book, BookDeletionRequest, Tag

User = get_user_model()


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Require an authenticated user with staff privileges (staff or superadmin)."""

    def test_func(self) -> bool:
        return self.request.user.is_staff

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("Staff privileges are required to manage books.")


class SuperAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Require an authenticated superadmin user."""

    def test_func(self) -> bool:
        return self.request.user.is_superuser

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("Superadmin privileges are required for this action.")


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
        context["has_pending_deletion"] = (
            self.request.user.is_authenticated
            and self.request.user.is_staff
            and self.object.deletion_requests.filter(
                status=BookDeletionRequest.Status.PENDING
            ).exists()
        )
        context["can_manage_book"] = (
            self.request.user.is_authenticated
            and (
                self.request.user.is_superuser
                or (
                    self.request.user.is_staff
                    and self.object.created_by_id == self.request.user.id
                )
            )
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


class BookManageListView(StaffRequiredMixin, ListView):
    """Staff and superadmin workspace listing all books (published and draft) for management."""

    model = Book
    template_name = "catalog/book_manage.html"
    context_object_name = "books"

    def get_queryset(self):
        pending_qs = BookDeletionRequest.objects.filter(
            book=OuterRef("pk"),
            status=BookDeletionRequest.Status.PENDING,
        )
        qs = (
            Book.objects.select_related("author", "created_by")
            .prefetch_related("tags")
            .annotate(has_pending_deletion=Exists(pending_qs))
            .order_by("-updated_at", "title")
        )
        if not self.request.user.is_superuser:
            qs = qs.filter(created_by=self.request.user)
        return qs


class BookCreateView(StaffRequiredMixin, CreateView):
    """Staff and superadmin view to create a new book."""

    model = Book
    form_class = BookForm
    template_name = "catalog/book_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, f'"{self.object.title}" has been added to the catalogue.')
        return response

    def get_success_url(self) -> str:
        if self.object.status == Book.Status.PUBLISHED:
            return self.object.get_absolute_url()
        return reverse("catalog:book_manage")


class BookUpdateView(StaffRequiredMixin, UpdateView):
    """Staff (own books) and superadmin (all books) view to edit an existing book."""

    model = Book
    form_class = BookForm
    template_name = "catalog/book_form.html"

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser:
            return qs
        return qs.filter(created_by=self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'"{self.object.title}" has been updated.')
        return response

    def get_success_url(self) -> str:
        if self.object.status == Book.Status.PUBLISHED:
            return self.object.get_absolute_url()
        return reverse("catalog:book_manage")


class BookDeleteRequestView(StaffRequiredMixin, View):
    """Allows staff to submit a removal request for a book they created."""

    template_name = "catalog/book_request_delete.html"

    def _get_staff_book(self, request, slug):
        book = get_object_or_404(Book, slug=slug)
        if not request.user.is_superuser and book.created_by_id != request.user.id:
            raise PermissionDenied("You can only request deletion for books you created.")
        return book

    def get(self, request, slug):
        book = self._get_staff_book(request, slug)
        if request.user.is_superuser:
            return redirect("catalog:book_delete", slug=book.slug)
        form = BookDeletionRequestForm()
        return render(request, self.template_name, {"book": book, "form": form})

    def post(self, request, slug):
        book = self._get_staff_book(request, slug)
        if request.user.is_superuser:
            return redirect("catalog:book_delete", slug=book.slug)

        if book.deletion_requests.filter(status=BookDeletionRequest.Status.PENDING).exists():
            messages.error(request, "A deletion request for this book is already pending admin approval.")
            return redirect("catalog:book_detail", slug=book.slug)

        form = BookDeletionRequestForm(request.POST)
        if form.is_valid():
            deletion_request = form.save(commit=False)
            deletion_request.book = book
            deletion_request.book_title = book.title
            deletion_request.book_slug = book.slug
            deletion_request.requested_by = request.user
            deletion_request.save()
            messages.success(
                request,
                f'Deletion request for "{book.title}" submitted for superadmin approval.',
            )
            return redirect("catalog:book_detail", slug=book.slug)

        return render(request, self.template_name, {"book": book, "form": form})


class BookDirectDeleteView(SuperAdminRequiredMixin, DeleteView):
    """Superadmin-only direct book deletion without needing approval."""

    model = Book
    template_name = "catalog/book_confirm_delete.html"
    success_url = reverse_lazy("catalog:book_list")

    def form_valid(self, form):
        title = self.object.title
        response = super().form_valid(form)
        messages.success(self.request, f'"{title}" has been permanently deleted.')
        return response


class StaffManageView(SuperAdminRequiredMixin, View):
    """Superadmin-only workspace to create staff accounts and provide credentials."""

    template_name = "catalog/staff_manage.html"

    def _context(self, form=None):
        return {
            "form": form or StaffAccountForm(),
            "staff_users": User.objects.filter(is_staff=True, is_superuser=False).order_by(
                "-date_joined"
            ),
        }

    def get(self, request):
        return render(request, self.template_name, self._context())

    def post(self, request):
        form = StaffAccountForm(request.POST)
        if form.is_valid():
            staff_user = form.save()
            messages.success(
                request,
                f'Staff account "{staff_user.username}" created with book-management access.',
            )
            return redirect("catalog:staff_manage")
        return render(request, self.template_name, self._context(form=form))


class DeletionApprovalListView(SuperAdminRequiredMixin, ListView):
    """Superadmin-only queue to approve or reject staff book deletion requests."""

    model = BookDeletionRequest
    template_name = "catalog/deletion_queue.html"
    context_object_name = "deletion_requests"

    def get_queryset(self):
        return BookDeletionRequest.objects.select_related(
            "book", "requested_by", "reviewed_by"
        )


class DeletionApproveView(SuperAdminRequiredMixin, View):
    """Approve a pending deletion request and remove the associated book."""

    def post(self, request, pk):
        deletion_request = get_object_or_404(
            BookDeletionRequest, pk=pk, status=BookDeletionRequest.Status.PENDING
        )
        book = deletion_request.book
        deletion_request.status = BookDeletionRequest.Status.APPROVED
        deletion_request.reviewed_by = request.user
        deletion_request.reviewed_at = timezone.now()
        deletion_request.book = None
        deletion_request.save()

        if book is not None:
            book.delete()

        messages.success(
            request,
            f'Approved deletion request and removed "{deletion_request.book_title}".',
        )
        return redirect("catalog:deletion_queue")


class DeletionRejectView(SuperAdminRequiredMixin, View):
    """Reject a pending deletion request and keep the book in the catalogue."""

    def post(self, request, pk):
        deletion_request = get_object_or_404(
            BookDeletionRequest, pk=pk, status=BookDeletionRequest.Status.PENDING
        )
        deletion_request.status = BookDeletionRequest.Status.REJECTED
        deletion_request.reviewed_by = request.user
        deletion_request.reviewed_at = timezone.now()
        deletion_request.save()
        messages.success(
            request,
            f'Rejected deletion request for "{deletion_request.book_title}".',
        )
        return redirect("catalog:deletion_queue")
