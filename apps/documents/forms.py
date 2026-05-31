"""Formulaires de gestion documentaire."""

from django import forms

from apps.accounts.forms import BootstrapMixin

from .models import Document, DocumentVersion


class DocumentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Document
        fields = [
            "title", "description", "category", "tags",
            "related_equipment", "related_incident",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class DocumentVersionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = DocumentVersion
        fields = ["version_label", "file", "notes"]
