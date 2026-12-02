"""Админка: те же сущности, что видят поддержка и финансы."""

from django.contrib import admin

from .models import Card, Client, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "created_at")
    search_fields = ("name", "email")


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("masked_number", "client", "currency", "status", "limit_amount", "spent_amount")
    list_filter = ("status", "currency")
    search_fields = ("masked_number", "client__name")
    inlines = [PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("external_id", "card", "amount", "currency", "status", "created_at")
    list_filter = ("status", "currency")
    search_fields = ("external_id", "card__masked_number")
