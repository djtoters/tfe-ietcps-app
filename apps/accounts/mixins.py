"""Mixins de contrôle d'accès basés sur les rôles métier.

Principe du moindre privilège : chaque vue déclare le niveau requis.
"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class EditorRequiredMixin(LoginRequiredMixin):
    """Réservé aux profils pouvant modifier (admin, technicien)."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if not request.user.can_edit:
            raise PermissionDenied(
                "Votre rôle ne permet pas de créer ou modifier cet élément."
            )
        return super().dispatch(request, *args, **kwargs)


class ValidatorRequiredMixin(LoginRequiredMixin):
    """Réservé aux profils pouvant valider/clôturer (admin, responsable)."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if not request.user.can_validate:
            raise PermissionDenied(
                "Votre rôle ne permet pas de valider cet élément."
            )
        return super().dispatch(request, *args, **kwargs)


class AdminRequiredMixin(LoginRequiredMixin):
    """Réservé aux administrateurs."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if not request.user.is_admin_role:
            raise PermissionDenied("Action réservée aux administrateurs.")
        return super().dispatch(request, *args, **kwargs)
