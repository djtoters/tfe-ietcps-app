"""Formulaires des incidents et problèmes."""

from django import forms

from apps.accounts.forms import BootstrapMixin
from apps.accounts.models import Role, User

from .models import (
    Incident,
    IncidentAttachment,
    IncidentComment,
    Problem,
)


def _assignable_users():
    """Utilisateurs pouvant être assignés (techniciens et admins)."""
    return User.objects.filter(
        is_active=True, role__in=[Role.ADMIN, Role.TECHNICIEN]
    )


class IncidentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Incident
        fields = [
            "title", "description", "category", "priority",
            "equipment", "service", "problem", "assigned_to",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = _assignable_users()
        self.fields["assigned_to"].required = False


class IncidentStatusForm(BootstrapMixin, forms.ModelForm):
    """Changement de statut, avec solution appliquée si résolu/clôturé."""

    class Meta:
        model = Incident
        fields = ["status", "resolution"]
        widgets = {"resolution": forms.Textarea(attrs={"rows": 3})}


class IncidentAssignForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Incident
        fields = ["assigned_to"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = _assignable_users()
        self.fields["assigned_to"].required = False


class IncidentCommentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = IncidentComment
        fields = ["body"]
        widgets = {"body": forms.Textarea(attrs={"rows": 2, "placeholder": "Ajouter une note de suivi…"})}


class IncidentAttachmentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = IncidentAttachment
        fields = ["file", "label"]


class ProblemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Problem
        fields = [
            "title", "description", "probable_cause",
            "workaround", "permanent_solution", "status",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "probable_cause": forms.Textarea(attrs={"rows": 2}),
            "workaround": forms.Textarea(attrs={"rows": 2}),
            "permanent_solution": forms.Textarea(attrs={"rows": 2}),
        }
