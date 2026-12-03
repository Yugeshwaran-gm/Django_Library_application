from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .forms import BookForm
from .models import Author, Book, BookDeletionRequest, Tag

User = get_user_model()


class BookQuerySetTests(TestCase):
    """Tests for custom BookQuerySet methods."""

    def test_published_and_search_queryset_methods(self):
        published_books = Book.objects.published()
        self.assertTrue(published_books.exists())
        self.assertFalse(
            published_books.filter(status=Book.Status.DRAFT).exists()
        )

        by_title = Book.objects.published().search("Earthsea")
        self.assertEqual(by_title.count(), 1)
        self.assertEqual(by_title.first().slug, "a-wizard-of-earthsea")

        by_author = Book.objects.published().search("Murakami")
        self.assertEqual(by_author.count(), 3)

        # Blank search returns all items in the queryset
        self.assertEqual(
            Book.objects.published().search("   ").count(),
            Book.objects.published().count(),
        )


class BookModelConstraintTests(TestCase):
    """Tests for database-level non-negative price and stock constraints."""

    def setUp(self):
        self.author = Author.objects.create(name="Test Author", slug="test-author")

    def test_negative_price_raises_integrity_error(self):
        with self.assertRaises(IntegrityError):
            Book.objects.create(
                title="Invalid Price Book",
                slug="invalid-price-book",
                author=self.author,
                price=Decimal("-1.00"),
                stock=1,
            )

    def test_negative_stock_raises_integrity_error(self):
        with self.assertRaises(IntegrityError):
            Book.objects.create(
                title="Invalid Stock Book",
                slug="invalid-stock-book",
                author=self.author,
                price=Decimal("10.00"),
                stock=-5,
            )


class PublicCatalogViewTests(TestCase):
    """Tests for public catalogue, detail, author, and statistics views."""

    def test_list_page_status_and_pagination(self):
        response = self.client.get(reverse("catalog:book_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["books"]), 6)
        self.assertNotContains(response, "Forthcoming Archipelago Notes")

        page_2 = self.client.get(reverse("catalog:book_list"), {"page": 2})
        self.assertEqual(page_2.status_code, 200)
        self.assertEqual(len(page_2.context["books"]), 6)

    def test_search_by_title_and_author(self):
        title_response = self.client.get(reverse("catalog:book_list"), {"q": "Deep Work"})
        self.assertEqual(title_response.status_code, 200)
        self.assertContains(title_response, "Deep Work")
        self.assertNotContains(title_response, "Norwegian Wood")

        author_response = self.client.get(reverse("catalog:book_list"), {"q": "Adichie"})
        self.assertEqual(author_response.status_code, 200)
        self.assertContains(author_response, "Americanah")
        self.assertContains(author_response, "Half of a Yellow Sun")

    def test_search_and_tag_filter_work_together_and_survive_pagination(self):
        # Create extra matching books so pagination is triggered under combined filter
        author = Author.objects.get(slug="ursula-k-le-guin")
        tag = Tag.objects.get(slug="fiction")
        for idx in range(1, 7):
            book = Book.objects.create(
                title=f"Earthsea Chronicle {idx}",
                slug=f"earthsea-chronicle-{idx}",
                author=author,
                price=Decimal("12.00"),
                status=Book.Status.PUBLISHED,
                stock=3,
            )
            book.tags.add(tag)

        response = self.client.get(
            reverse("catalog:book_list"),
            {"q": "Earthsea", "tag": "fiction"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])
        self.assertContains(response, "q=Earthsea")
        self.assertContains(response, "tag=fiction")

        page_2 = self.client.get(
            reverse("catalog:book_list"),
            {"q": "Earthsea", "tag": "fiction", "page": 2},
        )
        self.assertEqual(page_2.status_code, 200)
        self.assertEqual(page_2.context["search_query"], "Earthsea")
        self.assertEqual(page_2.context["active_tag"], "fiction")

    def test_detail_returns_404_for_draft_and_200_for_published(self):
        draft_url = reverse(
            "catalog:book_detail",
            kwargs={"slug": "forthcoming-archipelago-notes"},
        )
        self.assertEqual(self.client.get(draft_url).status_code, 404)

        pub_url = reverse(
            "catalog:book_detail",
            kwargs={"slug": "a-wizard-of-earthsea"},
        )
        response = self.client.get(pub_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A Wizard of Earthsea")

    def test_author_page_lists_only_published_books(self):
        url = reverse("catalog:author_detail", kwargs={"slug": "ursula-k-le-guin"})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A Wizard of Earthsea")
        self.assertNotContains(response, "Forthcoming Archipelago Notes")

    def test_statistics_page_annotations(self):
        response = self.client.get(reverse("catalog:statistics"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Books per Tag")
        self.assertContains(response, "Average Price per Author")
        tag_stats = {t.slug: t.book_count for t in response.context["tag_stats"]}
        self.assertGreater(tag_stats["fiction"], 0)


class StaffBookFormAndViewTests(TestCase):
    """Tests for BookForm validation and staff access controls."""

    def setUp(self):
        self.author = Author.objects.get(slug="cal-newport")
        self.staff_user = User.objects.create_user(
            username="librarian",
            password="safe-test-password-123",
            is_staff=True,
        )
        self.regular_user = User.objects.create_user(
            username="reader",
            password="safe-test-password-123",
            is_staff=False,
        )

    def test_published_book_requires_price_above_zero(self):
        form = BookForm(
            data={
                "title": "Zero Price Published",
                "slug": "zero-price-published",
                "author": self.author.pk,
                "price": "0.00",
                "status": Book.Status.PUBLISHED,
                "stock": 5,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("price", form.errors)

        draft_form = BookForm(
            data={
                "title": "Zero Price Draft",
                "slug": "zero-price-draft",
                "author": self.author.pk,
                "price": "0.00",
                "status": Book.Status.DRAFT,
                "stock": 0,
            }
        )
        self.assertTrue(draft_form.is_valid())

    def test_staff_views_require_login_and_staff_role(self):
        create_url = reverse("catalog:book_create")
        edit_url = reverse("catalog:book_edit", kwargs={"slug": "deep-work"})

        # Anonymous user is redirected to login
        anon_create = self.client.get(create_url)
        self.assertEqual(anon_create.status_code, 302)
        self.assertIn(reverse("login"), anon_create.url)

        anon_edit = self.client.get(edit_url)
        self.assertEqual(anon_edit.status_code, 302)

        # Authenticated non-staff user receives 403 Forbidden
        self.client.force_login(self.regular_user)
        self.assertEqual(self.client.get(create_url).status_code, 403)
        self.assertEqual(self.client.get(edit_url).status_code, 403)

        # Staff user can access and submit invalid form without losing input
        self.client.force_login(self.staff_user)
        self.assertEqual(self.client.get(create_url).status_code, 200)
        invalid_post = self.client.post(
            create_url,
            data={
                "title": "Preserved Title Input",
                "slug": "preserved-title-input",
                "author": self.author.pk,
                "price": "0.00",
                "status": Book.Status.PUBLISHED,
                "stock": 3,
            },
        )
        self.assertEqual(invalid_post.status_code, 200)
        self.assertContains(invalid_post, "Published books must have a price above zero.")
        self.assertContains(invalid_post, "Preserved Title Input")

        # Staff user can create a valid book with auto-generated slug and edit it
        valid_post = self.client.post(
            create_url,
            data={
                "title": "New Library Handbook",
                "slug": "",
                "author": self.author.pk,
                "price": "450.00",
                "status": Book.Status.PUBLISHED,
                "stock": 4,
            },
        )
        self.assertEqual(valid_post.status_code, 302)
        created = Book.objects.get(slug="new-library-handbook")
        self.assertEqual(created.price, Decimal("450.00"))

        edit_response = self.client.post(
            reverse("catalog:book_edit", kwargs={"slug": created.slug}),
            data={
                "title": "New Library Handbook Revised",
                "slug": created.slug,
                "author": self.author.pk,
                "price": "499.00",
                "status": Book.Status.PUBLISHED,
                "stock": 6,
            },
        )
        self.assertEqual(edit_response.status_code, 302)
        created.refresh_from_db()
        self.assertEqual(created.title, "New Library Handbook Revised")
        self.assertEqual(created.stock, 6)


class RBACAndDeletionApprovalTests(TestCase):
    """Tests for superadmin vs staff RBAC and book deletion approval workflow."""

    def setUp(self):
        self.superadmin = User.objects.create_superuser(
            username="superadmin@gmail.com",
            email="superadmin@gmail.com",
            password="Admin@123",
        )
        self.staff_user = User.objects.create_user(
            username="staff1",
            email="staff1@example.com",
            password="safe-staff-password-123",
            is_staff=True,
            is_superuser=False,
        )
        self.book = Book.objects.get(slug="deep-work")
        self.staff_book = Book.objects.create(
            title="Staff Authored Book",
            slug="staff-authored-book",
            author=self.book.author,
            price=Decimal("399.00"),
            status=Book.Status.PUBLISHED,
            stock=5,
            created_by=self.staff_user,
        )

    def test_only_superadmin_can_create_staff_accounts(self):
        staff_url = reverse("catalog:staff_manage")

        # Anonymous redirected to login
        self.assertEqual(self.client.get(staff_url).status_code, 302)

        # Non-superuser staff receives 403
        self.client.force_login(self.staff_user)
        self.assertEqual(self.client.get(staff_url).status_code, 403)

        # Superadmin can view and create a staff user with credentials
        self.client.force_login(self.superadmin)
        self.assertEqual(self.client.get(staff_url).status_code, 200)
        response = self.client.post(
            staff_url,
            data={
                "username": "librarian2",
                "email": "librarian2@example.com",
                "password": "StrongPassword@123",
            },
        )
        self.assertEqual(response.status_code, 302)
        created_staff = User.objects.get(username="librarian2")
        self.assertTrue(created_staff.is_staff)
        self.assertFalse(created_staff.is_superuser)

        # Staff can log in using either email or username
        staff_client = self.client_class()
        email_login = staff_client.post(
            reverse("login"),
            data={
                "username": "librarian2@example.com",
                "password": "StrongPassword@123",
            },
        )
        self.assertEqual(email_login.status_code, 302)
        self.assertEqual(staff_client.get(reverse("catalog:book_create")).status_code, 200)

    def test_staff_deletion_requires_superadmin_approval(self):
        request_url = reverse(
            "catalog:book_request_delete", kwargs={"slug": self.staff_book.slug}
        )
        other_request_url = reverse(
            "catalog:book_request_delete", kwargs={"slug": self.book.slug}
        )
        direct_delete_url = reverse(
            "catalog:book_delete", kwargs={"slug": self.staff_book.slug}
        )
        queue_url = reverse("catalog:deletion_queue")

        # Staff cannot delete directly, cannot view queue, and cannot request deletion for others' books
        self.client.force_login(self.staff_user)
        self.assertEqual(self.client.get(direct_delete_url).status_code, 403)
        self.assertEqual(self.client.get(queue_url).status_code, 403)
        self.assertEqual(self.client.post(other_request_url, data={"reason": "Nope"}).status_code, 403)

        # Staff submits deletion request for own book
        req_response = self.client.post(
            request_url,
            data={"reason": "Outdated edition"},
        )
        self.assertEqual(req_response.status_code, 302)
        deletion_req = BookDeletionRequest.objects.get(book=self.staff_book)
        self.assertEqual(deletion_req.status, BookDeletionRequest.Status.PENDING)
        self.assertTrue(Book.objects.filter(pk=self.staff_book.pk).exists())

        # Superadmin approves deletion request -> book removed
        self.client.force_login(self.superadmin)
        approve_url = reverse(
            "catalog:deletion_approve", kwargs={"pk": deletion_req.pk}
        )
        approve_response = self.client.post(approve_url)
        self.assertEqual(approve_response.status_code, 302)
        deletion_req.refresh_from_db()
        self.assertEqual(deletion_req.status, BookDeletionRequest.Status.APPROVED)
        self.assertFalse(Book.objects.filter(pk=self.staff_book.pk).exists())

    def test_superadmin_can_reject_deletion_request(self):
        deletion_req = BookDeletionRequest.objects.create(
            book=self.book,
            book_title=self.book.title,
            book_slug=self.book.slug,
            requested_by=self.staff_user,
            reason="Duplicate entry",
        )
        self.client.force_login(self.superadmin)
        reject_url = reverse(
            "catalog:deletion_reject", kwargs={"pk": deletion_req.pk}
        )
        response = self.client.post(reject_url)
        self.assertEqual(response.status_code, 302)
        deletion_req.refresh_from_db()
        self.assertEqual(deletion_req.status, BookDeletionRequest.Status.REJECTED)
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_admin_permissions_restrict_staff_to_books_only(self):
        self.client.force_login(self.staff_user)
        # Staff cannot access Authors, Tags, or Users in Django Admin
        self.assertEqual(self.client.get("/admin/catalog/author/").status_code, 403)
        self.assertEqual(self.client.get("/admin/catalog/tag/").status_code, 403)
        self.assertEqual(self.client.get("/admin/auth/user/").status_code, 403)
        # Staff can access Books list in Django Admin, but cannot delete
        self.assertEqual(self.client.get("/admin/catalog/book/").status_code, 200)
        self.assertEqual(
            self.client.get(f"/admin/catalog/book/{self.book.pk}/delete/").status_code,
            403,
        )

    def test_books_management_page_for_staff_and_superadmin(self):
        manage_url = reverse("catalog:book_manage")

        # Anonymous redirected
        self.assertEqual(self.client.get(manage_url).status_code, 302)

        # Staff sees only books they created, not other/seeded books
        self.client.force_login(self.staff_user)
        staff_res = self.client.get(manage_url)
        self.assertEqual(staff_res.status_code, 200)
        self.assertContains(staff_res, "Add New Book")
        self.assertContains(staff_res, "Staff Authored Book")
        self.assertNotContains(staff_res, "Forthcoming Archipelago Notes")
        self.assertNotContains(staff_res, "Deep Work")
        self.assertContains(staff_res, "Request Delete")
        self.assertEqual(
            self.client.get(reverse("catalog:book_edit", kwargs={"slug": self.book.slug})).status_code,
            404,
        )

        # Superadmin sees all books (own, staff-created, and seeded drafts) plus Edit & Delete
        self.client.force_login(self.superadmin)
        admin_res = self.client.get(manage_url)
        self.assertEqual(admin_res.status_code, 200)
        self.assertContains(admin_res, "Staff Authored Book")
        self.assertContains(admin_res, "Forthcoming Archipelago Notes")
        self.assertContains(admin_res, "Deep Work")
        self.assertContains(admin_res, reverse("catalog:book_delete", kwargs={"slug": self.staff_book.slug}))
