from decimal import Decimal

import pytest

from cards.models import Card, Client


@pytest.fixture
def client_obj():
    """Клиент сервиса (не путать с django test client)."""
    return Client.objects.create(name="ООО Ромашка", email="ads@romashka.test")


@pytest.fixture
def card(client_obj):
    return Card.objects.create(
        client=client_obj,
        masked_number="•••• 4242",
        currency="RUB",
        limit_amount=Decimal("10000.00"),
    )
