"""Formulaires pour les équipements et services."""

from django import forms

from apps.accounts.forms import BootstrapMixin

from .models import Equipment, Service


class EquipmentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Equipment
        fields = [
            "name", "equipment_type", "site", "ip_address", "vlan", "role",
            "operating_system", "location", "criticality", "status",
            "services", "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
            "services": forms.SelectMultiple(attrs={"size": 6}),
        }


class ServiceForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Service
        fields = [
            "name", "service_type", "site", "description",
            "criticality", "status",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}
