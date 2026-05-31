"""Modèle d'utilisateur et gestion des rôles applicatifs.

L'application définit quatre rôles métier (cf. cahier des charges) :

* ``ADMIN``       : administrateur, gère tout ;
* ``TECHNICIEN``  : crée et traite les incidents, équipements, documents ;
* ``RESPONSABLE`` : superviseur, consulte les indicateurs et valide ;
* ``LECTEUR``     : consultation seule.

Chaque rôle est associé à un groupe Django (créé par la commande
``init_roles``) qui porte les permissions effectives. Le champ ``role``
ci-dessous reste la source de vérité métier et est synchronisé avec le
groupe correspondant à chaque sauvegarde.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    ADMIN = "ADMIN", _("Administrateur")
    TECHNICIEN = "TECHNICIEN", _("Technicien")
    RESPONSABLE = "RESPONSABLE", _("Responsable / Superviseur")
    LECTEUR = "LECTEUR", _("Lecteur")


class User(AbstractUser):
    """Utilisateur de l'application d'exploitation de l'infrastructure."""

    role = models.CharField(
        _("rôle"),
        max_length=20,
        choices=Role.choices,
        default=Role.LECTEUR,
        help_text=_("Rôle métier déterminant les droits dans l'application."),
    )
    job_title = models.CharField(_("fonction"), max_length=120, blank=True)
    phone = models.CharField(_("téléphone"), max_length=40, blank=True)

    class Meta:
        verbose_name = _("utilisateur")
        verbose_name_plural = _("utilisateurs")
        ordering = ["username"]

    def __str__(self):
        full = self.get_full_name()
        return f"{full} ({self.username})" if full else self.username

    # --- Aides de contrôle d'accès utilisées par les vues/templates --- #

    @property
    def is_admin_role(self) -> bool:
        return self.role == Role.ADMIN or self.is_superuser

    @property
    def is_technicien(self) -> bool:
        return self.role == Role.TECHNICIEN

    @property
    def is_responsable(self) -> bool:
        return self.role == Role.RESPONSABLE

    @property
    def is_lecteur(self) -> bool:
        return self.role == Role.LECTEUR

    @property
    def can_edit(self) -> bool:
        """Peut créer/modifier des données métier (hors simple lecture)."""
        return self.is_admin_role or self.is_technicien

    @property
    def can_validate(self) -> bool:
        """Peut valider/clôturer (responsable et admin)."""
        return self.is_admin_role or self.is_responsable
