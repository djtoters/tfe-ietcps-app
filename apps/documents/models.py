"""Gestion documentaire de l'infrastructure.

Permet de centraliser la documentation technique (réseau, AD, sécurité,
sauvegarde, Azure, supervision, procédures, schémas), avec un versioning
simple et la possibilité de lier un document à un équipement ou un incident.

C'est un point fortement attendu : permettre à une autre personne de
reprendre l'infrastructure sans difficulté.
"""

import os

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class DocumentCategory(models.Model):
    """Catégorie de document (réseau, AD, sécurité, Azure, procédures…)."""

    name = models.CharField(_("nom"), max_length=80, unique=True)
    slug = models.SlugField(_("identifiant"), max_length=80, unique=True)
    description = models.CharField(_("description"), max_length=200, blank=True)

    class Meta:
        verbose_name = _("catégorie de document")
        verbose_name_plural = _("catégories de document")
        ordering = ["name"]

    def __str__(self):
        return self.name


class Document(models.Model):
    """Document technique avec métadonnées et versions successives."""

    title = models.CharField(_("titre"), max_length=200)
    description = models.TextField(_("description"), blank=True)
    category = models.ForeignKey(
        DocumentCategory, on_delete=models.PROTECT, related_name="documents",
        verbose_name=_("catégorie"),
    )
    tags = models.CharField(
        _("mots-clés"), max_length=255, blank=True,
        help_text=_("Mots-clés séparés par des virgules (recherche)."),
    )
    related_equipment = models.ForeignKey(
        "inventory.Equipment", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="documents", verbose_name=_("équipement lié"),
    )
    related_incident = models.ForeignKey(
        "incidents.Incident", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="documents", verbose_name=_("incident lié"),
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="documents_created", verbose_name=_("créé par"),
    )
    created_at = models.DateTimeField(_("date de création"), auto_now_add=True)
    updated_at = models.DateTimeField(_("dernière mise à jour"), auto_now=True)

    class Meta:
        verbose_name = _("document")
        verbose_name_plural = _("documents")
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("documents:detail", args=[self.pk])

    @property
    def latest_version(self):
        return self.versions.order_by("-uploaded_at").first()

    @property
    def version_count(self):
        return self.versions.count()


def document_version_path(instance, filename):
    return f"documents/{instance.document_id}/{filename}"


class DocumentVersion(models.Model):
    """Version d'un document (versioning simple)."""

    document = models.ForeignKey(
        Document, on_delete=models.CASCADE, related_name="versions",
        verbose_name=_("document"),
    )
    version_label = models.CharField(_("version"), max_length=40, default="1.0")
    file = models.FileField(_("fichier"), upload_to=document_version_path, blank=True)
    notes = models.CharField(_("notes de version"), max_length=255, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="document_versions", verbose_name=_("déposé par"),
    )
    uploaded_at = models.DateTimeField(_("date de dépôt"), auto_now_add=True)

    class Meta:
        verbose_name = _("version de document")
        verbose_name_plural = _("versions de document")
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.document.title} — v{self.version_label}"

    @property
    def filename(self):
        return os.path.basename(self.file.name) if self.file else ""
