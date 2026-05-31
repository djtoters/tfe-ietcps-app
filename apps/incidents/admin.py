from django.contrib import admin

from .models import (
    Incident,
    IncidentAttachment,
    IncidentCategory,
    IncidentComment,
    IncidentHistory,
    Problem,
)


class IncidentCommentInline(admin.TabularInline):
    model = IncidentComment
    extra = 0


class IncidentHistoryInline(admin.TabularInline):
    model = IncidentHistory
    extra = 0
    readonly_fields = ("field", "old_value", "new_value", "user", "timestamp")
    can_delete = False


class IncidentAttachmentInline(admin.TabularInline):
    model = IncidentAttachment
    extra = 0


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "priority", "status", "assigned_to", "created_at")
    list_filter = ("status", "priority", "category")
    search_fields = ("title", "description")
    autocomplete_fields = ()
    inlines = [IncidentCommentInline, IncidentHistoryInline, IncidentAttachmentInline]


@admin.register(IncidentCategory)
class IncidentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "created_by", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "description")
