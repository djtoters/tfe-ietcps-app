"""Crée les groupes Django correspondant aux rôles et y associe les permissions.

À exécuter après les migrations :

    python manage.py init_roles

Mapping des permissions (principe du moindre privilège) :

* ADMIN       : toutes les permissions (géré aussi via is_superuser/role).
* TECHNICIEN  : add/change/view sur incidents, équipements, services,
                documents, commentaires, pièces jointes, problèmes.
* RESPONSABLE : view partout + clôture/assignation d'incidents (validation).
* LECTEUR     : view uniquement.
"""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from apps.accounts.models import Role

# Modèles (app_label.model) manipulables par les techniciens.
TECH_MODELS = [
    ("incidents", "incident"),
    ("incidents", "incidentcomment"),
    ("incidents", "incidenthistory"),
    ("incidents", "incidentattachment"),
    ("incidents", "problem"),
    ("inventory", "equipment"),
    ("inventory", "service"),
    ("documents", "document"),
    ("documents", "documentversion"),
]

VIEW_MODELS = TECH_MODELS + [
    ("audit", "auditlog"),
    ("incidents", "incidentcategory"),
    ("documents", "documentcategory"),
]


def perms_for(models, actions):
    codenames = [f"{action}_{model}" for _, model in models for action in actions]
    return Permission.objects.filter(codename__in=codenames)


class Command(BaseCommand):
    help = "Crée les groupes de rôles et leurs permissions."

    def handle(self, *args, **options):
        # ADMIN : toutes les permissions.
        admin_group, _ = Group.objects.get_or_create(name=Role.ADMIN)
        admin_group.permissions.set(Permission.objects.all())

        # TECHNICIEN : add/change/view sur les modèles métier.
        tech_group, _ = Group.objects.get_or_create(name=Role.TECHNICIEN)
        tech_perms = perms_for(TECH_MODELS, ["add", "change", "view"])
        tech_group.permissions.set(tech_perms)

        # RESPONSABLE : view partout + assignation/clôture d'incidents.
        resp_group, _ = Group.objects.get_or_create(name=Role.RESPONSABLE)
        resp_perms = list(perms_for(VIEW_MODELS, ["view"]))
        resp_perms += list(
            Permission.objects.filter(
                codename__in=["assign_incident", "close_incident"]
            )
        )
        resp_group.permissions.set(resp_perms)

        # LECTEUR : view uniquement.
        reader_group, _ = Group.objects.get_or_create(name=Role.LECTEUR)
        reader_group.permissions.set(perms_for(VIEW_MODELS, ["view"]))

        self.stdout.write(self.style.SUCCESS("Rôles et permissions initialisés."))
        for group in (admin_group, tech_group, resp_group, reader_group):
            self.stdout.write(f"  - {group.name}: {group.permissions.count()} permission(s)")
