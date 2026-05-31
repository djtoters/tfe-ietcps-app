from django.contrib import admin

from .models import Equipment, Service


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "equipment_type", "site", "ip_address", "criticality", "status")
    list_filter = ("equipment_type", "site", "criticality", "status")
    search_fields = ("name", "ip_address", "role", "operating_system")
    filter_horizontal = ("services",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "service_type", "site", "criticality", "status")
    list_filter = ("service_type", "site", "criticality", "status")
    search_fields = ("name", "description")
