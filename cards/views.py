"""Вьюхи: список карт, карточка с историей платежей, создание карты, списание."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import CreateView, ListView, View

from .forms import CardForm, ChargeForm
from .models import Card
from .services import DomainError, charge_card


class CardListView(ListView):
    model = Card
    template_name = "cards/card_list.html"
    context_object_name = "cards"

    def get_queryset(self):
        return Card.objects.select_related("client")


class CardDetailView(View):
    template_name = "cards/card_detail.html"

    def get(self, request, pk: int):
        card = get_object_or_404(Card.objects.select_related("client"), pk=pk)
        return render(
            request,
            self.template_name,
            {"card": card, "payments": card.payments.all(), "form": ChargeForm()},
        )

    def post(self, request, pk: int):
        card = get_object_or_404(Card.objects.select_related("client"), pk=pk)
        form = ChargeForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                self.template_name,
                {"card": card, "payments": card.payments.all(), "form": form},
            )
        try:
            charge_card(
                card,
                form.cleaned_data["amount"],
                form.cleaned_data["external_id"],
                form.cleaned_data["description"],
            )
        except DomainError as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, "Платёж проведён.")
        return redirect("card-detail", pk=card.pk)


class CardCreateView(CreateView):
    model = Card
    form_class = CardForm
    template_name = "cards/card_form.html"

    def get_success_url(self):
        return f"/cards/{self.object.pk}/"
