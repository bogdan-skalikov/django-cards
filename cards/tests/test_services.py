import pytest

pytestmark = pytest.mark.django_db

from cards.models import Card, Payment
from cards.services import (
    CardInactive,
    CurrencyMismatch,
    DomainError,
    DuplicatePayment,
    InvalidAmount,
    LimitExceeded,
    charge_card,
)


def test_charge_reduces_remaining(card):
    payment = charge_card(card, "1500.00", "ext-1", "Пополнение рекламы")

    card.refresh_from_db()
    assert payment.status == Payment.Status.OK
    assert card.spent_amount == 1500
    assert card.remaining == 8500


def test_charge_rejects_zero_amount(card):
    with pytest.raises(InvalidAmount):
        charge_card(card, "0", "ext-zero")


def test_charge_rejects_negative_amount(card):
    with pytest.raises(InvalidAmount):
        charge_card(card, "-100", "ext-negative")


def test_charge_rejects_non_numeric(card):
    with pytest.raises(InvalidAmount):
        charge_card(card, "сто рублей", "ext-text")


def test_charge_over_limit(card):
    with pytest.raises(LimitExceeded):
        charge_card(card, "10000.01", "ext-over")

    assert Payment.objects.count() == 0
    card.refresh_from_db()
    assert card.spent_amount == 0


def test_charge_exactly_limit(card):
    charge_card(card, "10000.00", "ext-exact")

    card.refresh_from_db()
    assert card.remaining == 0


def test_charge_on_frozen_card(card):
    card.status = Card.Status.FROZEN
    card.save(update_fields=["status"])

    with pytest.raises(CardInactive):
        charge_card(card, "100", "ext-frozen")


def test_charge_with_other_currency(card):
    with pytest.raises(CurrencyMismatch):
        charge_card(card, "100", "ext-usd", currency="USD")


def test_duplicate_external_id(card):
    charge_card(card, "100", "ext-dup")

    with pytest.raises(DuplicatePayment):
        charge_card(card, "100", "ext-dup")

    card.refresh_from_db()
    assert card.spent_amount == 100


def test_domain_errors_are_one_family(card):
    with pytest.raises(DomainError):
        charge_card(card, "0", "ext-family")
