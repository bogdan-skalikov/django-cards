"""Демо-данные: клиент, карта и несколько платежей."""

from decimal import Decimal

from django.core.management.base import BaseCommand

from cards.models import Card, Client
from cards.services import DomainError, charge_card


class Command(BaseCommand):
    help = "Создаёт демо-клиента, карту и платежи"

    def handle(self, *args, **options):
        owner, _ = Client.objects.get_or_create(
            email="demo@cardflow.test",
            defaults={"name": "ООО Демо-Реклама"},
        )
        card, _ = Card.objects.get_or_create(
            client=owner,
            masked_number="•••• 4242",
            defaults={"limit_amount": Decimal("10000.00"), "currency": "RUB"},
        )

        for i, amount in enumerate(["1500.00", "2500.00", "990.00"], start=1):
            external_id = f"seed-{card.pk}-{i}"
            try:
                charge_card(card, amount, external_id, "Демо-списание")
            except DomainError as exc:
                self.stdout.write(self.style.WARNING(f"{external_id}: {exc}"))

        card.refresh_from_db()
        self.stdout.write(
            self.style.SUCCESS(
                f"Карта {card.masked_number}: лимит {card.limit_amount}, "
                f"потрачено {card.spent_amount}, остаток {card.remaining}"
            )
        )
