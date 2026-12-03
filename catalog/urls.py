from django.urls import path

from .views import (
    AuthorDetailView,
    BookCreateView,
    BookDeleteRequestView,
    BookDetailView,
    BookDirectDeleteView,
    BookListView,
    BookManageListView,
    BookUpdateView,
    DeletionApproveView,
    DeletionApprovalListView,
    DeletionRejectView,
    StaffManageView,
    StatisticsView,
)

app_name = "catalog"

urlpatterns = [
    path("", BookListView.as_view(), name="book_list"),
    path("statistics/", StatisticsView.as_view(), name="statistics"),
    path("staff/", StaffManageView.as_view(), name="staff_manage"),
    path("staff/deletions/", DeletionApprovalListView.as_view(), name="deletion_queue"),
    path("staff/deletions/<int:pk>/approve/", DeletionApproveView.as_view(), name="deletion_approve"),
    path("staff/deletions/<int:pk>/reject/", DeletionRejectView.as_view(), name="deletion_reject"),
    path("books/manage/", BookManageListView.as_view(), name="book_manage"),
    path("books/new/", BookCreateView.as_view(), name="book_create"),
    path("books/<slug:slug>/", BookDetailView.as_view(), name="book_detail"),
    path("books/<slug:slug>/edit/", BookUpdateView.as_view(), name="book_edit"),
    path("books/<slug:slug>/request-delete/", BookDeleteRequestView.as_view(), name="book_request_delete"),
    path("books/<slug:slug>/delete/", BookDirectDeleteView.as_view(), name="book_delete"),
    path("authors/<slug:slug>/", AuthorDetailView.as_view(), name="author_detail"),
]
