from decimal import Decimal

from django.db import migrations

INR_PRICES = {
    "a-wizard-of-earthsea": Decimal("399.00"),
    "the-left-hand-of-darkness": Decimal("449.00"),
    "steering-the-craft": Decimal("349.00"),
    "kafka-on-the-shore": Decimal("499.00"),
    "norwegian-wood": Decimal("425.00"),
    "what-i-talk-about-when-i-talk-about-running": Decimal("375.00"),
    "deep-work": Decimal("520.00"),
    "slow-productivity": Decimal("599.00"),
    "americanah": Decimal("475.00"),
    "half-of-a-yellow-sun": Decimal("495.00"),
    "thinking-in-systems": Decimal("550.00"),
    "the-limits-to-growth-revisited": Decimal("649.00"),
}

PREVIOUS_PRICES = {
    "a-wizard-of-earthsea": Decimal("14.50"),
    "the-left-hand-of-darkness": Decimal("16.00"),
    "steering-the-craft": Decimal("15.00"),
    "kafka-on-the-shore": Decimal("17.95"),
    "norwegian-wood": Decimal("15.50"),
    "what-i-talk-about-when-i-talk-about-running": Decimal("14.00"),
    "deep-work": Decimal("18.50"),
    "slow-productivity": Decimal("21.00"),
    "americanah": Decimal("16.75"),
    "half-of-a-yellow-sun": Decimal("17.25"),
    "thinking-in-systems": Decimal("19.50"),
    "the-limits-to-growth-revisited": Decimal("22.00"),
}


def set_inr_prices(apps, schema_editor):
    Book = apps.get_model("catalog", "Book")
    for slug, price in INR_PRICES.items():
        Book.objects.filter(slug=slug).update(price=price)


def revert_prices(apps, schema_editor):
    Book = apps.get_model("catalog", "Book")
    for slug, price in PREVIOUS_PRICES.items():
        Book.objects.filter(slug=slug).update(price=price)


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0002_seed_sample_books"),
    ]

    operations = [
        migrations.RunPython(set_inr_prices, reverse_code=revert_prices),
    ]
