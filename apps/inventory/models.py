"""Inventaire de l'infrastructure : équipements et services.

Les incidents et les documents peuvent être rattachés à un équipement ou à
un service, ce qui relie directement l'application à l'infrastructure
hybride Maison <-> Azure décrite dans la documentation du TFE.
"""

from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class Criticality(models.TextChoices):
    LOW = "LOW", _("Faible")
    MEDIUM = "MEDIUM", _("Moyenne")
    HIGH = "HIGH", _("Élevée")
    CRITICAL = "CRITICAL", _("Critique")


class OperationalStatus(models.TextChoices):
    ACTIVE = "ACTIVE", _("En service")
    MAINTENANCE = "MAINTENANCE", _("En maintenance")
    DEGRADED = "DEGRADED", _("Dégradé")
    DECOMMISSIONED = "DECOMMISSIONED", _("Hors service")
    PLANNED = "PLANNED", _("Planifié / à venir")


class Site(models.TextChoices):
    HOME = "HOME", _("Site maison (192.168.8.0/24)")
    AZURE = "AZURE", _("Azure (10.60.0.0/16)")
    VPN = "VPN", _("Tunnel VPN (10.250.0.0/30)")
    OTHER = "OTHER", _("Autre")


class EquipmentType(models.TextChoices):
    DC = "DC", _("Contrôleur de domaine")
    FILE_SERVER = "FILE_SERVER", _("Serveur de fichiers")
    WEB_SERVER = "WEB_SERVER", _("Serveur web")
    VM = "VM", _("Machine virtuelle")
    FIREWALL = "FIREWALL", _("Pare-feu")
    SWITCH = "SWITCH", _("Switch")
    ROUTER = "ROUTER", _("Routeur / passerelle")
    AZURE_RESOURCE = "AZURE_RESOURCE", _("Ressource Azure")
    BACKUP = "BACKUP", _("Système de sauvegarde")
    MONITORING = "MONITORING", _("Supervision")
    OTHER = "OTHER", _("Autre")


class ServiceType(models.TextChoices):
    DNS = "DNS", _("DNS")
    DHCP = "DHCP", _("DHCP")
    AD = "AD", _("Active Directory")
    VPN = "VPN", _("VPN")
    BACKUP = "BACKUP", _("Sauvegarde")
    MONITORING = "MONITORING", _("Supervision")
    FILE = "FILE", _("Partage de fichiers")
    WEB = "WEB", _("Web / applicatif")
    AZURE = "AZURE", _("Service Azure")
    OTHER = "OTHER", _("Autre")


class Equipment(models.Model):
    """Équipement physique ou virtuel de l'infrastructure."""

    name = models.CharField(_("nom"), max_length=120, unique=True)
    equipment_type = models.CharField(
        _("type"), max_length=20, choices=EquipmentType.choices
    )
    site = models.CharField(
        _("site / emplacement réseau"), max_length=10, choices=Site.choices,
        default=Site.HOME,
    )
    ip_address = models.GenericIPAddressField(_("adresse IP"), null=True, blank=True)
    vlan = models.CharField(_("VLAN / sous-réseau"), max_length=60, blank=True)
    role = models.CharField(_("rôle"), max_length=200, blank=True)
    operating_system = models.CharField(_("système d'exploitation"), max_length=120, blank=True)
    location = models.CharField(_("localisation physique"), max_length=160, blank=True)
    criticality = models.CharField(
        _("criticité"), max_length=10, choices=Criticality.choices,
        default=Criticality.MEDIUM,
    )
    status = models.CharField(
        _("statut"), max_length=15, choices=OperationalStatus.choices,
        default=OperationalStatus.ACTIVE,
    )
    services = models.ManyToManyField(
        "Service", blank=True, related_name="equipments",
        verbose_name=_("services hébergés"),
    )
    notes = models.TextField(_("remarques techniques"), blank=True)
    date_added = models.DateField(_("date d'ajout"), auto_now_add=True)
    updated_at = models.DateTimeField(_("dernière mise à jour"), auto_now=True)

    class Meta:
        verbose_name = _("équipement")
        verbose_name_plural = _("équipements")
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("inventory:equipment_detail", args=[self.pk])

    @property
    def is_critical(self):
        return self.criticality in {Criticality.HIGH, Criticality.CRITICAL}

    @property
    def open_incidents_count(self):
        return self.incidents.exclude(status__in=["RESOLVED", "CLOSED"]).count()


class Service(models.Model):
    """Service logique fourni par l'infrastructure (DNS, AD, VPN, sauvegarde…)."""

    name = models.CharField(_("nom"), max_length=120, unique=True)
    service_type = models.CharField(
        _("type"), max_length=15, choices=ServiceType.choices
    )
    site = models.CharField(
        _("site"), max_length=10, choices=Site.choices, default=Site.HOME
    )
    description = models.TextField(_("description"), blank=True)
    criticality = models.CharField(
        _("criticité"), max_length=10, choices=Criticality.choices,
        default=Criticality.HIGH,
    )
    status = models.CharField(
        _("statut"), max_length=15, choices=OperationalStatus.choices,
        default=OperationalStatus.ACTIVE,
    )
    date_added = models.DateField(_("date d'ajout"), auto_now_add=True)
    updated_at = models.DateTimeField(_("dernière mise à jour"), auto_now=True)

    class Meta:
        verbose_name = _("service")
        verbose_name_plural = _("services")
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("inventory:service_detail", args=[self.pk])

    @property
    def is_critical(self):
        return self.criticality in {Criticality.HIGH, Criticality.CRITICAL}
