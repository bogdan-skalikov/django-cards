"""Модели: клиент, карта, платёж.

Номер карты целиком не хранится: только маска (последние 4 цифры), как в реальном
сервисе виртуальных карт.
"""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

ZERO = Decimal("0.00")


class Client(models.Model):
    """Рекламодатель или команда, которой выписываются карты."""

    name = models.CharField("Название", max_length=120)
    email = models.EmailField("Email", unique=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self) -> str:
        return self.name


class Card(models.Model):
    """Виртуальная карта с лимитом. Лимит и потраченное — в валюте карты."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Активна"
        FROZEN = "frozen", "Заморожена"
        CLOSED = "closed", "Закрыта"

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="cards", verbose_name="Клиент")
    masked_number = models.CharField("Номер", max_length=19, help_text="Формат: •••• 4242")
    currency = models.CharField("Валюта", max_length=3, default="RUB")
    status = models.CharField("Статус", max_length=10, choices=Status.choices, default=Status.ACTIVE)
    limit_amount = models.DecimalField("Лимит", max_digits=12, decimal_places=2)
    spent_amount = models.DecimalField("Потрачено", max_digits=12, decimal_places=2, default=ZERO)
    created_at = models.DateTimeField("Создана", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Карта"
        verbose_name_plural = "Карты"

    def __str__(self) -> str:
        return f"{self.masked_number} ({self.client})"

    @property
    def remaining(self) -> Decimal:
        """Сколько ещё можно потратить."""
        return self.limit_amount - self.spent_amount

    @property
    def is_active(self) -> bool:
        return self.status == self.Status.ACTIVE

    def clean(self) -> None:
        if self.limit_amount is not None and self.limit_amount < ZERO:
            raise ValidationError({"limit_amount": "Лимит не может быть отрицательным."})
        if self.spent_amount is not None and self.limit_amount is not None and self.spent_amount > self.limit_amount:
            raise ValidationError({"spent_amount": "Потрачено больше лимита."})


class Payment(models.Model):
    """Попытка списания. Отклонённые попытки тоже сохраняются — для разбора инцидентов."""

    class Status(models.TextChoices):
        OK = "ok", "Проведён"
        DECLINED = "declined", "Отклонён"

    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="payments", verbose_name="Карта")
    amount = models.DecimalField("Сумма", max_digits=12, decimal_places=2)
    currency = models.CharField("Валюта", max_length=3, default="RUB")
    description = models.CharField("Назначение", max_length=200, blank=True)
    external_id = models.CharField("ID во внешней системе", max_length=64, unique=True)
    status = models.CharField("Статус", max_length=10, choices=Status.choices, default=Status.OK)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Платёж"
        verbose_name_plural = "Платежи"

    def __str__(self) -> str:
        return f"{self.amount} {self.currency} — {self.card.masked_number}"
