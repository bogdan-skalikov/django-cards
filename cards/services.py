"""Бизнес-правила списания.

Правила вынесены из вью и моделей: их проще тестировать и переиспользовать
(в админке, в management-команде, в будущем API).
"""

from decimal import Decimal, InvalidOperation

from django.db import transaction

from .models import Card, Payment


class DomainError(Exception):
    """Ошибка бизнес-правила, которую можно показать пользователю."""


class InvalidAmount(DomainError):
    pass


class CardInactive(DomainError):
    pass


class LimitExceeded(DomainError):
    pass


class CurrencyMismatch(DomainError):
    pass


class DuplicatePayment(DomainError):
    pass


def charge_card(card: Card, amount, external_id: str, description: str = "", currency: str | None = None) -> Payment:
    """Списать сумму с карты, если это разрешено правилами.

    Блокировка строки (select_for_update) не даёт двум одновременным списаниям
    пройти по одному и тому же остатку лимита.
    """
    try:
        amount = Decimal(str(amount)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise InvalidAmount("Сумма должна быть числом.") from None

    if amount <= 0:
        raise InvalidAmount("Сумма должна быть больше нуля.")

    if currency is not None and currency != card.currency:
        raise CurrencyMismatch(f"Валюта платежа {currency} не совпадает с валютой карты {card.currency}.")

    with transaction.atomic():
        card = Card.objects.select_for_update().get(pk=card.pk)

        if not card.is_active:
            raise CardInactive(f"Карта в статусе «{card.get_status_display()}», списание запрещено.")

        if Payment.objects.filter(external_id=external_id).exists():
            raise DuplicatePayment(f"Платёж с ID {external_id} уже был обработан.")

        if amount > card.remaining:
            raise LimitExceeded(f"Недостаточно лимита: доступно {card.remaining} {card.currency}.")

        payment = Payment.objects.create(
            card=card,
            amount=amount,
            currency=card.currency,
            description=description,
            external_id=external_id,
            status=Payment.Status.OK,
        )
        card.spent_amount += amount
        card.save(update_fields=["spent_amount"])

    return payment
