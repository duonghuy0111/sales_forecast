import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.products.models import Category, Product

CATEGORIES = ["Điện thoại", "Laptop", "Phụ kiện", "Gia dụng", "Thời trang", "Mỹ phẩm"]


class Command(BaseCommand):
    help = "Tạo danh mục và sản phẩm mẫu (chạy lại nhiều lần vẫn an toàn)"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=200)
        parser.add_argument("--seed", type=int, default=42)

    @transaction.atomic
    def handle(self, *args, **opts):
        rng = random.Random(opts["seed"])
        categories = [Category.objects.get_or_create(name=n)[0] for n in CATEGORIES]
        existing = set(Product.objects.values_list("sku", flat=True))

        products = []
        for i in range(1, opts["count"] + 1):
            sku = f"SKU{i:05d}"
            if sku in existing:
                continue
            category = rng.choice(categories)
            cost = Decimal(rng.randrange(50, 5000)) * 1000
            price = (cost * Decimal(rng.randrange(110, 160)) / 100).quantize(Decimal("1"))
            products.append(
                Product(
                    sku=sku,
                    name=f"{category.name} mẫu {i}",
                    category=category,
                    price=price,
                    cost_price=cost,
                    stock_qty=(
                        rng.choice([0, 3, 5]) if rng.random() < 0.1 else rng.randrange(20, 300)
                    ),
                )
            )
        Product.objects.bulk_create(products, batch_size=500)
        self.stdout.write(self.style.SUCCESS(f"Đã tạo {len(products)} sản phẩm"))
