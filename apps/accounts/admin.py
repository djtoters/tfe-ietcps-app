from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "get_full_name", "email", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Profil métier", {"fields": ("role", "job_title", "phone")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Profil métier", {"fields": ("role", "job_title", "phone", "email")}),
    )
