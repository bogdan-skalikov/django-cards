"""Формы: создание карты и списание."""

from django import forms

from .models import Card

CURRENCIES = [("RUB", "RUB"), ("USD", "USD"), ("EUR", "EUR")]


class CardForm(forms.ModelForm):
    currency = forms.ChoiceField(choices=CURRENCIES, label="Валюта")

    class Meta:
        model = Card
        fields = ["client", "masked_number", "currency", "limit_amount"]
        labels = {"masked_number": "Номер карты (маска)", "limit_amount": "Лимит"}

    def clean_limit_amount(self):
        amount = self.cleaned_data["limit_amount"]
        if amount <= 0:
            raise forms.ValidationError("Лимит должен быть больше нуля.")
        return amount


class ChargeForm(forms.Form):
    amount = forms.DecimalField(label="Сумма", max_digits=12, decimal_places=2, min_value=0.01)
    external_id = forms.CharField(label="ID платежа во внешней системе", max_length=64)
    description = forms.CharField(label="Назначение", max_length=200, required=False)
