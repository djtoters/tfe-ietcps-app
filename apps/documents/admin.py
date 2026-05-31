from django.contrib import admin

from .models import Document, DocumentCategory, DocumentVersion


class DocumentVersionInline(admin.TabularInline):
    model = DocumentVersion
    extra = 0


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "created_by", "updated_at")
    list_filter = ("category",)
    search_fields = ("title", "description", "tags")
    inlines = [DocumentVersionInline]


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
