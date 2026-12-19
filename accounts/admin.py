from django.contrib import admin

from .models import Account


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("user", "verified_at", "show_on_leaderboard")
    readonly_fields = ("user", "email", "verified_at")
    search_fields = ("user__username", "email")

    def has_add_permission(self, request):
        return False
