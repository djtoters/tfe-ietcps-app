"""Journal d'audit : traçabilité des actions importantes.

Toute action sensible (création, modification, changement de statut,
assignation, suppression, connexion…) génère une entrée immuable dans
ce journal afin d'assurer la traçabilité et la responsabilité.
"""

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class AuditAction(models.TextChoices):
    CREATE = "CREATE", _("Création")
    UPDATE = "UPDATE", _("Modification")
    DELETE = "DELETE", _("Suppression")
    STATUS_CHANGE = "STATUS_CHANGE", _("Changement de statut")
    PRIORITY_CHANGE = "PRIORITY_CHANGE", _("Changement de priorité")
    ASSIGN = "ASSIGN", _("Assignation")
    LOGIN = "LOGIN", _("Connexion")
    LOGOUT = "LOGOUT", _("Déconnexion")
    LOGIN_FAILED = "LOGIN_FAILED", _("Échec de connexion")


class AuditLog(models.Model):
    """Entrée immuable du journal d'audit."""

    timestamp = models.DateTimeField(_("horodatage"), auto_now_add=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_entries",
        verbose_name=_("utilisateur"),
    )
    action = models.CharField(_("action"), max_length=20, choices=AuditAction.choices)
    target_type = models.CharField(
        _("type d'objet"), max_length=120, blank=True,
        help_text=_("Nom du modèle concerné (ex. Incident, Equipment)."),
    )
    target_id = models.CharField(_("identifiant"), max_length=64, blank=True)
    target_repr = models.CharField(_("objet concerné"), max_length=255, blank=True)
    description = models.TextField(_("détail"), blank=True)
    ip_address = models.GenericIPAddressField(_("adresse IP"), null=True, blank=True)

    class Meta:
        verbose_name = _("entrée d'audit")
        verbose_name_plural = _("journal d'audit")
        ordering = ["-timestamp"]

    def __str__(self):
        who = self.user.username if self.user else "système"
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {who} — {self.get_action_display()} {self.target_repr}".strip()
