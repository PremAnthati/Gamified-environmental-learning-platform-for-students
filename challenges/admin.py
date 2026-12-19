from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAuditAdmin(admin.ModelAdmin):
    list_display = ("submission", "decision", "reviewer", "reviewed_at")
    list_filter = ("decision",)
    search_fields = (
        "submission__student__username",
        "submission__challenge__title",
        "reviewer__username",
    )
    readonly_fields = ("submission", "reviewer", "decision", "remarks", "reviewed_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
