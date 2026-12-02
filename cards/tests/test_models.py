from decimal import Decimal

import pytest

pytestmark = pytest.mark.django_db
from django.core.exceptions import ValidationError

from cards.models import Card


def test_remaining_is_limit_minus_spent(card):
    card.spent_amount = Decimal("2500.00")
    assert card.remaining == Decimal("7500.00")


def test_new_card_is_active(card):
    assert card.is_active is True


def test_card_with_negative_limit_is_invalid(card):
    card.limit_amount = "-1.00"
    with pytest.raises(ValidationError):
        card.full_clean()


def test_spent_cannot_exceed_limit(card):
    card.spent_amount = "10001.00"
    with pytest.raises(ValidationError):
        card.full_clean()
