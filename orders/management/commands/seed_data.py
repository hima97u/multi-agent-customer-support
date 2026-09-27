import random
import uuid
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from faker import Faker

from orders.models import Order, Product, RefundRequest


class Command(BaseCommand):
    """Seed synthetic data for pipeline load-testing, not production data."""

    help = "Seed synthetic orders, delivery data, and refund history for load-testing."

    def add_arguments(self, parser):
        parser.add_argument("--orders", type=int, default=2000)
        parser.add_argument("--deliveries", type=int, default=1500)
        parser.add_argument("--refunds", type=int, default=800)
        parser.add_argument("--ingest", action="store_true")

    def handle(self, *args, **options):
        order_count = options["orders"]
        delivery_count = options["deliveries"]
        refund_count = options["refunds"]

        if min(order_count, delivery_count, refund_count) < 0:
            raise CommandError("Record counts cannot be negative.")
        if delivery_count > order_count:
            raise CommandError(
                "--deliveries cannot exceed --orders because delivery data is stored on Order."
            )

        fake = Faker()
        with transaction.atomic():
            user_count = max(1, min(order_count, refund_count, 500))
            users = [
                User(
                    username=f"seed_{uuid.uuid4().hex}",
                    first_name=fake.first_name(),
                    last_name=fake.last_name(),
                    email=fake.unique.email(),
                )
                for _ in range(user_count)
            ]
            users = User.objects.bulk_create(users)

            product_count = max(1, min(order_count, 100))
            products = [
                Product(
                    name=fake.unique.catch_phrase()[:255],
                    description=fake.sentence(),
                    price=Decimal(
                        f"{fake.pydecimal(left_digits=3, right_digits=2, positive=True)}"
                    ),
                    category=fake.word()[:100],
                    in_stock=True,
                )
                for _ in range(product_count)
            ]
            products = Product.objects.bulk_create(products)

            order_rows = []
            for index in range(order_count):
                user = random.choice(users)
                product = random.choice(products)
                has_delivery = index < delivery_count
                status = random.choice([choice[0] for choice in Order.STATUS_CHOICES])
                order_rows.append(
                    Order(
                        user_id=user.id,
                        product_id=product.id,
                        product_name=product.name,
                        amount=product.price,
                        status=status,
                        carrier=fake.random_element(
                            elements=("DHL", "FedEx", "UPS", "BlueDart")
                        )
                        if has_delivery
                        else "",
                        tracking_number=fake.bothify(text="??##########")
                        if has_delivery
                        else "",
                        delivery=fake.address().replace("\n", ", ") if has_delivery else "",
                        created_at=fake.date_time_between(
                            start_date="-2y",
                            end_date="now",
                            tzinfo=timezone.get_current_timezone(),
                        ),
                    )
                )
            orders = Order.objects.bulk_create(order_rows)

            refund_rows = []
            for _ in range(refund_count):
                order = random.choice(orders)
                refund_rows.append(
                    RefundRequest(
                        order_id=order.id,
                        user_id=order.user_id,
                        reason=fake.sentence(),
                        status=random.choice(
                            [choice[0] for choice in RefundRequest.STATUS_CHOICES]
                        ),
                        created_at=fake.date_time_between(
                            start_date=order.created_at,
                            end_date="now",
                            tzinfo=timezone.get_current_timezone(),
                        ),
                    )
                )
            refunds = RefundRequest.objects.bulk_create(refund_rows)

        ingested_count = 0
        if options["ingest"]:
            from support.rag import ingest_database_records

            ingested_count = ingest_database_records(
                [order.id for order in orders],
                [refund.id for refund in refunds],
            )

        self.stdout.write(f"Orders created: {len(orders)}")
        self.stdout.write(
            f"Delivery records created: {delivery_count} (delivery fields on Order; no separate Delivery model)"
        )
        self.stdout.write(f"Refund history records created: {len(refunds)}")
        self.stdout.write(f"Total persisted rows created: {len(orders) + len(refunds)}")
        if options["ingest"]:
            self.stdout.write(f"RAG records ingested: {ingested_count}")