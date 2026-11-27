from datetime import date
from decimal import Decimal

from django.db import migrations


def seed_library_data(apps, schema_editor):
    Author = apps.get_model("catalog", "Author")
    Tag = apps.get_model("catalog", "Tag")
    Book = apps.get_model("catalog", "Book")

    authors_data = [
        (
            "ursula-k-le-guin",
            "Ursula K. Le Guin",
            "American author celebrated for speculative fiction, anthropology-inspired worldbuilding, and essays on craft.",
        ),
        (
            "haruki-murakami",
            "Haruki Murakami",
            "Japanese novelist whose works blend surrealism, solitude, jazz, and quiet everyday rituals.",
        ),
        (
            "cal-newport",
            "Cal Newport",
            "Computer science professor and writer exploring deep focus, craftsmanship, and deliberate technology use.",
        ),
        (
            "chimamanda-ngozi-adichie",
            "Chimamanda Ngozi Adichie",
            "Nigerian writer known for luminous portraits of identity, migration, and contemporary history.",
        ),
        (
            "donella-meadows",
            "Donella Meadows",
            "Environmental scientist and systems thinker who shaped modern understanding of complex feedback loops.",
        ),
    ]

    authors = {}
    for slug, name, bio in authors_data:
        author, _ = Author.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "bio": bio},
        )
        authors[slug] = author

    tags_data = [
        ("fiction", "Fiction"),
        ("speculative", "Speculative"),
        ("essays", "Essays"),
        ("systems", "Systems"),
        ("craft", "Craft"),
        ("classics", "Classics"),
    ]

    tags = {}
    for slug, name in tags_data:
        tag, _ = Tag.objects.get_or_create(
            slug=slug,
            defaults={"name": name},
        )
        tags[slug] = tag

    books_data = [
        {
            "slug": "a-wizard-of-earthsea",
            "title": "A Wizard of Earthsea",
            "author": "ursula-k-le-guin",
            "price": Decimal("14.50"),
            "status": "published",
            "published_at": date(1968, 11, 1),
            "stock": 9,
            "tags": ["fiction", "speculative", "classics"],
            "description": "Young Ged discovers the true weight of names, balance, and shadow across the archipelago of Earthsea.",
        },
        {
            "slug": "the-left-hand-of-darkness",
            "title": "The Left Hand of Darkness",
            "author": "ursula-k-le-guin",
            "price": Decimal("16.00"),
            "status": "published",
            "published_at": date(1969, 3, 1),
            "stock": 6,
            "tags": ["fiction", "speculative", "classics"],
            "description": "An envoy on the winter planet Gethen navigates diplomacy, endurance, and unfamiliar kinship.",
        },
        {
            "slug": "steering-the-craft",
            "title": "Steering the Craft",
            "author": "ursula-k-le-guin",
            "price": Decimal("15.00"),
            "status": "published",
            "published_at": date(2015, 9, 1),
            "stock": 4,
            "tags": ["essays", "craft"],
            "description": "A concise, practical handbook on rhythm, point of view, and clarity in narrative prose.",
        },
        {
            "slug": "kafka-on-the-shore",
            "title": "Kafka on the Shore",
            "author": "haruki-murakami",
            "price": Decimal("17.95"),
            "status": "published",
            "published_at": date(2002, 9, 12),
            "stock": 7,
            "tags": ["fiction", "speculative"],
            "description": "Two intertwined journeys across Japan converge in a quiet private library in Takamatsu.",
        },
        {
            "slug": "norwegian-wood",
            "title": "Norwegian Wood",
            "author": "haruki-murakami",
            "price": Decimal("15.50"),
            "status": "published",
            "published_at": date(1987, 9, 4),
            "stock": 11,
            "tags": ["fiction", "classics"],
            "description": "A nostalgic reflection on loss, memory, and coming of age in late-1960s Tokyo.",
        },
        {
            "slug": "what-i-talk-about-when-i-talk-about-running",
            "title": "What I Talk About When I Talk About Running",
            "author": "haruki-murakami",
            "price": Decimal("14.00"),
            "status": "published",
            "published_at": date(2007, 10, 5),
            "stock": 5,
            "tags": ["essays", "craft"],
            "description": "Meditations on endurance, daily routine, and how long-distance running sustains creative work.",
        },
        {
            "slug": "deep-work",
            "title": "Deep Work",
            "author": "cal-newport",
            "price": Decimal("18.50"),
            "status": "published",
            "published_at": date(2016, 1, 5),
            "stock": 12,
            "tags": ["craft", "systems"],
            "description": "Rules for focused, distraction-free concentration in an increasingly fragmented working world.",
        },
        {
            "slug": "slow-productivity",
            "title": "Slow Productivity",
            "author": "cal-newport",
            "price": Decimal("21.00"),
            "status": "published",
            "published_at": date(2024, 3, 5),
            "stock": 8,
            "tags": ["craft", "essays"],
            "description": "A sustainable philosophy for doing fewer things, working at a natural pace, and obsessing over quality.",
        },
        {
            "slug": "americanah",
            "title": "Americanah",
            "author": "chimamanda-ngozi-adichie",
            "price": Decimal("16.75"),
            "status": "published",
            "published_at": date(2013, 5, 14),
            "stock": 10,
            "tags": ["fiction"],
            "description": "A sweeping story of love, belonging, and cultural observation spanning Lagos, Princeton, and London.",
        },
        {
            "slug": "half-of-a-yellow-sun",
            "title": "Half of a Yellow Sun",
            "author": "chimamanda-ngozi-adichie",
            "price": Decimal("17.25"),
            "status": "published",
            "published_at": date(2006, 8, 11),
            "stock": 4,
            "tags": ["fiction", "classics"],
            "description": "Personal loyalties and moral courage tested during the turbulent years of the Nigerian Civil War.",
        },
        {
            "slug": "thinking-in-systems",
            "title": "Thinking in Systems",
            "author": "donella-meadows",
            "price": Decimal("19.50"),
            "status": "published",
            "published_at": date(2008, 12, 3),
            "stock": 14,
            "tags": ["systems", "essays"],
            "description": "An accessible primer on stocks, flows, feedback loops, and leverage points in complex systems.",
        },
        {
            "slug": "the-limits-to-growth-revisited",
            "title": "The Limits to Growth: Reflections",
            "author": "donella-meadows",
            "price": Decimal("22.00"),
            "status": "published",
            "published_at": date(2004, 6, 1),
            "stock": 3,
            "tags": ["systems", "classics"],
            "description": "Long-horizon essays examining ecological balance, resource stewardship, and global modeling.",
        },
        {
            "slug": "forthcoming-archipelago-notes",
            "title": "Forthcoming Archipelago Notes",
            "author": "ursula-k-le-guin",
            "price": Decimal("0.00"),
            "status": "draft",
            "published_at": None,
            "stock": 0,
            "tags": ["essays"],
            "description": "Unpublished archival notes held in draft status for librarian review.",
        },
    ]

    for item in books_data:
        book, created = Book.objects.get_or_create(
            slug=item["slug"],
            defaults={
                "title": item["title"],
                "author": authors[item["author"]],
                "price": item["price"],
                "status": item["status"],
                "published_at": item["published_at"],
                "stock": item["stock"],
                "description": item["description"],
            },
        )
        if created:
            book.tags.set([tags[t] for t in item["tags"]])


def unseed_library_data(apps, schema_editor):
    Book = apps.get_model("catalog", "Book")
    slugs = [
        "a-wizard-of-earthsea",
        "the-left-hand-of-darkness",
        "steering-the-craft",
        "kafka-on-the-shore",
        "norwegian-wood",
        "what-i-talk-about-when-i-talk-about-running",
        "deep-work",
        "slow-productivity",
        "americanah",
        "half-of-a-yellow-sun",
        "thinking-in-systems",
        "the-limits-to-growth-revisited",
        "forthcoming-archipelago-notes",
    ]
    Book.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_library_data, reverse_code=unseed_library_data),
    ]
