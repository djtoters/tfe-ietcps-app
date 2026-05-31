"""Gestion des incidents et des problèmes récurrents (approche ITIL).

Cycle de vie d'un incident :
    NOUVEAU -> EN_COURS -> EN_ATTENTE -> RESOLU -> CLOTURE

Chaque changement de statut, d'assignation ou de priorité est tracé dans
l'historique (``IncidentHistory``) et dans le journal d'audit.
"""

import os

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class IncidentPriority(models.TextChoices):
    LOW = "LOW", _("Faible")
    MEDIUM = "MEDIUM", _("Moyen")
    HIGH = "HIGH", _("Élevé")
    CRITICAL = "CRITICAL", _("Critique")


class IncidentStatus(models.TextChoices):
    NEW = "NEW", _("Nouveau")
    IN_PROGRESS = "IN_PROGRESS", _("En cours")
    ON_HOLD = "ON_HOLD", _("En attente")
    RESOLVED = "RESOLVED", _("Résolu")
    CLOSED = "CLOSED", _("Clôturé")


OPEN_STATUSES = [IncidentStatus.NEW, IncidentStatus.IN_PROGRESS, IncidentStatus.ON_HOLD]


class IncidentCategory(models.Model):
    """Catégorie d'incident (réseau, serveur, sauvegarde, sécurité, Azure, AD, VPN…)."""

    name = models.CharField(_("nom"), max_length=80, unique=True)
    slug = models.SlugField(_("identifiant"), max_length=80, unique=True)
    description = models.CharField(_("description"), max_length=200, blank=True)

    class Meta:
        verbose_name = _("catégorie d'incident")
        verbose_name_plural = _("catégories d'incident")
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProblemStatus(models.TextChoices):
    OPEN = "OPEN", _("Ouvert")
    INVESTIGATING = "INVESTIGATING", _("En investigation")
    WORKAROUND = "WORKAROUND", _("Contournement en place")
    RESOLVED = "RESOLVED", _("Résolu")
    CLOSED = "CLOSED", _("Clôturé")


class Problem(models.Model):
    """Problème de fond : cause racine reliant plusieurs incidents (ITIL)."""

    title = models.CharField(_("titre"), max_length=200)
    description = models.TextField(_("description"))
    probable_cause = models.TextField(_("cause probable"), blank=True)
    workaround = models.TextField(_("solution de contournement (temporaire)"), blank=True)
    permanent_solution = models.TextField(_("solution définitive"), blank=True)
    status = models.CharField(
        _("statut"), max_length=15, choices=ProblemStatus.choices,
        default=ProblemStatus.OPEN,
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="problems_created", verbose_name=_("créé par"),
    )
    created_at = models.DateTimeField(_("date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("dernière mise à jour"), auto_now=True)

    class Meta:
        verbose_name = _("problème")
        verbose_name_plural = _("problèmes")
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("incidents:problem_detail", args=[self.pk])


class Incident(models.Model):
    """Incident lié à l'exploitation de l'infrastructure."""

    title = models.CharField(_("titre"), max_length=200)
    description = models.TextField(_("description"))
    category = models.ForeignKey(
        IncidentCategory, on_delete=models.PROTECT, related_name="incidents",
        verbose_name=_("catégorie"),
    )
    priority = models.CharField(
        _("priorité"), max_length=10, choices=IncidentPriority.choices,
        default=IncidentPriority.MEDIUM,
    )
    status = models.CharField(
        _("statut"), max_length=15, choices=IncidentStatus.choices,
        default=IncidentStatus.NEW, db_index=True,
    )
    equipment = models.ForeignKey(
        "inventory.Equipment", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="incidents", verbose_name=_("équipement concerné"),
    )
    service = models.ForeignKey(
        "inventory.Service", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="incidents", verbose_name=_("service concerné"),
    )
    problem = models.ForeignKey(
        Problem, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="incidents", verbose_name=_("problème rattaché"),
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="incidents_assigned", verbose_name=_("assigné à"),
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="incidents_created", verbose_name=_("créé par"),
    )
    resolution = models.TextField(_("solution appliquée"), blank=True)
    created_at = models.DateTimeField(_("date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("dernière mise à jour"), auto_now=True)
    resolved_at = models.DateTimeField(_("date de résolution"), null=True, blank=True)
    closed_at = models.DateTimeField(_("date de clôture"), null=True, blank=True)

    class Meta:
        verbose_name = _("incident")
        verbose_name_plural = _("incidents")
        ordering = ["-created_at"]
        permissions = [
            ("assign_incident", "Peut assigner un incident"),
            ("close_incident", "Peut clôturer un incident"),
        ]

    def __str__(self):
        return f"#{self.pk} — {self.title}"

    def get_absolute_url(self):
        return reverse("incidents:incident_detail", args=[self.pk])

    @property
    def is_open(self):
        return self.status in OPEN_STATUSES

    @property
    def is_critical(self):
        return self.priority == IncidentPriority.CRITICAL

    def apply_status_side_effects(self):
        """Met à jour les dates de résolution/clôture selon le statut."""
        if self.status == IncidentStatus.RESOLVED and self.resolved_at is None:
            self.resolved_at = timezone.now()
        if self.status == IncidentStatus.CLOSED and self.closed_at is None:
            self.closed_at = timezone.now()


class IncidentComment(models.Model):
    """Commentaire / note de suivi sur un incident."""

    incident = models.ForeignKey(
        Incident, on_delete=models.CASCADE, related_name="comments",
        verbose_name=_("incident"),
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="incident_comments", verbose_name=_("auteur"),
    )
    body = models.TextField(_("commentaire"))
    created_at = models.DateTimeField(_("date"), auto_now_add=True)

    class Meta:
        verbose_name = _("commentaire")
        verbose_name_plural = _("commentaires")
        ordering = ["created_at"]

    def __str__(self):
        return f"Commentaire de {self.author} sur {self.incident}"


class IncidentHistory(models.Model):
    """Historique des changements importants d'un incident."""

    incident = models.ForeignKey(
        Incident, on_delete=models.CASCADE, related_name="history",
        verbose_name=_("incident"),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="incident_changes", verbose_name=_("auteur du changement"),
    )
    field = models.CharField(_("champ"), max_length=60)
    old_value = models.CharField(_("ancienne valeur"), max_length=255, blank=True)
    new_value = models.CharField(_("nouvelle valeur"), max_length=255, blank=True)
    timestamp = models.DateTimeField(_("horodatage"), auto_now_add=True)

    class Meta:
        verbose_name = _("entrée d'historique")
        verbose_name_plural = _("historique")
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.field}: {self.old_value} -> {self.new_value}"


def attachment_path(instance, filename):
    return f"incidents/{instance.incident_id}/{filename}"


class IncidentAttachment(models.Model):
    """Pièce jointe liée à un incident (capture, log, document)."""

    incident = models.ForeignKey(
        Incident, on_delete=models.CASCADE, related_name="attachments",
        verbose_name=_("incident"),
    )
    file = models.FileField(_("fichier"), upload_to=attachment_path)
    label = models.CharField(_("libellé"), max_length=160, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="incident_attachments", verbose_name=_("déposé par"),
    )
    uploaded_at = models.DateTimeField(_("date de dépôt"), auto_now_add=True)

    class Meta:
        verbose_name = _("pièce jointe")
        verbose_name_plural = _("pièces jointes")
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.label or os.path.basename(self.file.name)

    @property
    def filename(self):
        return os.path.basename(self.file.name)
