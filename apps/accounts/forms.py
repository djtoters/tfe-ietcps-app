"""Formulaires de gestion des utilisateurs."""

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserChangeForm,
    UserCreationForm,
)

from .models import User


class BootstrapMixin:
    """Applique les classes Bootstrap aux widgets du formulaire."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            css = "form-check-input" if isinstance(widget, forms.CheckboxInput) else "form-control"
            if isinstance(widget, forms.Select):
                css = "form-select"
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{existing} {css}".strip()


class LoginForm(BootstrapMixin, AuthenticationForm):
    pass


class UserCreateForm(BootstrapMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "first_name", "last_name", "email", "role", "job_title", "phone"]


class UserUpdateForm(BootstrapMixin, UserChangeForm):
    password = None  # le mot de passe se change via la vue dédiée

    class Meta:
        model = User
        fields = [
            "username", "first_name", "last_name", "email",
            "role", "job_title", "phone", "is_active",
        ]
