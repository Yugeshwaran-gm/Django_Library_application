from django.urls import path

from .views import (
    AuthorDetailView,
    BookCreateView,
    BookDetailView,
    BookListView,
    BookUpdateView,
    StatisticsView,
)

app_name = "catalog"

urlpatterns = [
    path("", BookListView.as_view(), name="book_list"),
    path("statistics/", StatisticsView.as_view(), name="statistics"),
    path("books/new/", BookCreateView.as_view(), name="book_create"),
    path("books/<slug:slug>/", BookDetailView.as_view(), name="book_detail"),
    path("books/<slug:slug>/edit/", BookUpdateView.as_view(), name="book_edit"),
    path("authors/<slug:slug>/", AuthorDetailView.as_view(), name="author_detail"),
]

