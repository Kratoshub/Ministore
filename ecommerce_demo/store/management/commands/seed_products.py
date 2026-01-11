import random
from decimal import Decimal
from urllib.parse import quote_plus

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from store.models import Category, Product


ADJECTIVES = [
    "Premium",
    "Classic",
    "Modern",
    "Eco",
    "Compact",
    "Smart",
    "Elegant",
    "Durable",
    "Lightweight",
    "Wireless",
    "Portable",
    "Pro",
    "Ultra",
    "Budget",
]

NOUNS = [
    "Backpack",
    "Headphones",
    "Coffee Mug",
    "Laptop Stand",
    "Water Bottle",
    "Sneakers",
    "T-Shirt",
    "Desk Lamp",
    "Bluetooth Speaker",
    "Notebook",
    "Phone Case",
    "Wrist Watch",
    "Sunglasses",
    "Gaming Mouse",
    "Keyboard",
    "Yoga Mat",
    "Perfume",
    "Hoodie",
    "Power Bank",
    "Camera Bag",
]

CATEGORY_NAMES = [
    "Electronics",
    "Fashion",
    "Home & Kitchen",
    "Accessories",
    "Sports",
    "Books & Stationery",
]


NOUN_TO_QUERY = {
    "Backpack": "backpack",
    "Headphones": "headphones",
    "Coffee Mug": "coffee mug",
    "Laptop Stand": "laptop stand",
    "Water Bottle": "water bottle",
    "Sneakers": "sneakers",
    "T-Shirt": "t-shirt",
    "Desk Lamp": "desk lamp",
    "Bluetooth Speaker": "bluetooth speaker",
    "Notebook": "notebook stationery",
    "Phone Case": "phone case",
    "Wrist Watch": "wrist watch",
    "Sunglasses": "sunglasses",
    "Gaming Mouse": "gaming mouse",
    "Keyboard": "mechanical keyboard",
    "Yoga Mat": "yoga mat",
    "Perfume": "perfume bottle",
    "Hoodie": "hoodie",
    "Power Bank": "power bank",
    "Camera Bag": "camera bag",
}


def _keyword_for_product_name(name: str) -> str:
    lowered = (name or "").lower()
    for noun, query in NOUN_TO_QUERY.items():
        if noun.lower() in lowered:
            return query
    return "product"


def _image_url(query: str, seed: int) -> str:
    # No API key needed. Returns a relevant random image.
    # Example: https://source.unsplash.com/featured/800x600/?backpack&sig=123
    q = quote_plus(query)
    return f"https://source.unsplash.com/featured/800x600/?{q}&sig={seed}"


class Command(BaseCommand):
    help = "Seed the database with categories and random demo products."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=120, help="Number of products to create (default: 120)")
        parser.add_argument("--clear", action="store_true", help="Delete existing products before seeding")
        parser.add_argument(
            "--update-images",
            action="store_true",
            help="Update image_url for existing products based on their names",
        )

    def handle(self, *args, **options):
        count = max(int(options["count"]), 0)
        clear = bool(options["clear"])
        update_images = bool(options["update_images"])

        categories = []
        for name in CATEGORY_NAMES:
            slug = slugify(name)
            category, _ = Category.objects.get_or_create(name=name, defaults={"slug": slug})
            if category.slug != slug:
                category.slug = slug
                category.save(update_fields=["slug"])
            categories.append(category)

        if clear:
            Product.objects.all().delete()

        if update_images and Product.objects.exists():
            updated = 0
            for idx, product in enumerate(Product.objects.select_related("category").order_by("id"), start=1):
                query = _keyword_for_product_name(product.name)
                product.image_url = _image_url(query=query, seed=5000 + idx)
                product.save(update_fields=["image_url"])
                updated += 1
            self.stdout.write(self.style.SUCCESS(f"Updated images for {updated} existing products."))

        created = 0
        for i in range(count):
            category = random.choice(categories)
            name = f"{random.choice(ADJECTIVES)} {random.choice(NOUNS)}"

            # Avoid duplicates by adding a suffix if needed.
            if Product.objects.filter(name=name, category=category).exists():
                name = f"{name} {random.randint(2, 999)}"

            price = Decimal(random.randrange(199, 9999)) / Decimal("1")
            description = (
                f"{name} in {category.name}. "
                "High quality, great value, and perfect for everyday use."
            )

            query = _keyword_for_product_name(name)

            Product.objects.create(
                category=category,
                name=name,
                price=price,
                description=description,
                image_url=_image_url(query=query, seed=1000 + i),
            )
            created += 1

        if created:
            self.stdout.write(self.style.SUCCESS(f"Seeded {created} products across {len(categories)} categories."))
