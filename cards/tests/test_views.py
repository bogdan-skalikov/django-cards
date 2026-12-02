import pytest
from django.urls import reverse

from cards.models import Card, Payment


@pytest.mark.django_db
def test_card_list_shows_cards(client, card):
    response = client.get(reverse("card-list"))

    assert response.status_code == 200
    assert card.masked_number.encode() in response.content


@pytest.mark.django_db
def test_card_detail_shows_remaining(client, card):
    response = client.get(reverse("card-detail", args=[card.pk]))

    assert response.status_code == 200


@pytest.mark.django_db
def test_charge_via_view(client, card):
    response = client.post(
        reverse("card-detail", args=[card.pk]),
        {"amount": "500.00", "external_id": "view-1", "description": "тест"},
        follow=True,
    )

    assert response.status_code == 200
    assert Payment.objects.filter(external_id="view-1").exists()
    card.refresh_from_db()
    assert card.spent_amount == 500


@pytest.mark.django_db
def test_charge_over_limit_via_view_shows_error(client, card):
    response = client.post(
        reverse("card-detail", args=[card.pk]),
        {"amount": "99999.00", "external_id": "view-2"},
        follow=True,
    )

    assert response.status_code == 200
    assert "Недостаточно лимита" in response.content.decode()
    assert not Payment.objects.filter(external_id="view-2").exists()


@pytest.mark.django_db
def test_create_card_via_view(client, client_obj):
    response = client.post(
        reverse("card-create"),
        {"client": client_obj.pk, "masked_number": "•••• 5555", "currency": "USD", "limit_amount": "500.00"},
        follow=True,
    )

    assert response.status_code == 200
    assert Card.objects.filter(masked_number="•••• 5555", currency="USD").exists()
