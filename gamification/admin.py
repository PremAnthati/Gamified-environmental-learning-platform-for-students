from django.contrib import admin

from .models import Badge, PointsTransaction


@admin.register(PointsTransaction)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ("student", "points", "submission", "quiz", "earned_at")
    search_fields = ("student__username",)
    readonly_fields = ("student", "submission", "quiz", "points", "earned_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(Badge)
