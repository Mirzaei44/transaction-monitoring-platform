from django.contrib import admin

from .models import AccountReport


@admin.register(AccountReport)
class AccountReportAdmin(admin.ModelAdmin):
    list_display = ("id", "account", "status", "task_id", "created_at", "completed_at")
    list_filter = ("status", "created_at", "completed_at")
    search_fields = ("account__name", "account__user__username", "task_id")