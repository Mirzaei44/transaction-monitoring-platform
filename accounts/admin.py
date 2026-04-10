from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Account, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    pass


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "balance", "currency", "is_active", "created_at")
    list_filter = ("currency", "is_active", "created_at")
    search_fields = ("name", "user__username", "user__email")