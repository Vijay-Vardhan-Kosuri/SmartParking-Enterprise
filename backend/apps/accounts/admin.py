from django.contrib import admin

from apps.accounts.models import LoginHistory, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "full_name", "primary_role", "is_active", "is_verified", "created_at")
    list_filter = ("primary_role", "is_active", "is_verified")
    search_fields = ("email", "full_name")


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ("email_attempted", "ip_address", "success", "created_at")
    list_filter = ("success",)
