from django.contrib import admin

from .models import Author, Book, BookDeletionRequest, Tag


class SuperAdminOnlyAdminMixin:
    """Restrict management of this resource to superadmins only."""

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(Author)
class AuthorAdmin(SuperAdminOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Tag)
class TagAdmin(SuperAdminOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "price", "stock", "created_by", "published_at")
    list_filter = ("status", "tags", "author")
    search_fields = ("title", "author__name")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("tags",)
    date_hierarchy = "published_at"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(created_by=request.user)

    def save_model(self, request, obj, form, change):
        if not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def has_module_permission(self, request):
        return request.user.is_staff

    def has_view_permission(self, request, obj=None):
        return request.user.is_staff

    def has_add_permission(self, request):
        return request.user.is_staff

    def has_change_permission(self, request, obj=None):
        return request.user.is_staff

    def has_delete_permission(self, request, obj=None):
        # Staff must request deletion; only superadmins can delete directly.
        return request.user.is_superuser


@admin.register(BookDeletionRequest)
class BookDeletionRequestAdmin(SuperAdminOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("book_title", "requested_by", "status", "reviewed_by", "created_at")
    list_filter = ("status",)
    search_fields = ("book_title", "requested_by__username")
