from django.contrib import admin

from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "account",
        "transaction_type",
        "amount",
        "status",
        "reference",
        "created_at",
    )
    list_filter = ("transaction_type", "status", "created_at")
    search_fields = ("reference", "account__name", "account__user__username")