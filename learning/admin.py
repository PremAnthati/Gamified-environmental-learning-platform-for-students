from django.contrib import admin

from .models import Lesson, Module, ModuleAssignment


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "difficulty", "published", "open_enrollment")
    list_filter = ("difficulty", "published")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}
    inlines = (LessonInline,)


admin.site.register(ModuleAssignment)
