"""Signaux du module comptes.

* Synchronise automatiquement l'utilisateur avec le groupe Django
  correspondant à son rôle métier.
* Journalise les connexions / déconnexions / échecs de connexion.
"""

from django.contrib.auth.models import Group
from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
    user_login_failed,
)
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.audit.models import AuditAction
from apps.audit.services import log_action

from .models import Role, User


@receiver(post_save, sender=User)
def sync_user_group(sender, instance, **kwargs):
    """Aligne l'appartenance aux groupes sur le rôle de l'utilisateur."""
    role_groups = {r.value for r in Role}
    target_group = instance.role

    # Retire les autres groupes de rôle, ajoute celui correspondant au rôle.
    current = set(instance.groups.values_list("name", flat=True))
    to_remove = (current & role_groups) - {target_group}
    if to_remove:
        instance.groups.remove(*Group.objects.filter(name__in=to_remove))
    if target_group not in current:
        group, _ = Group.objects.get_or_create(name=target_group)
        instance.groups.add(group)


@receiver(user_logged_in)
def on_login(sender, request, user, **kwargs):
    log_action(AuditAction.LOGIN, user=user, description="Connexion réussie")


@receiver(user_logged_out)
def on_logout(sender, request, user, **kwargs):
    if user is not None:
        log_action(AuditAction.LOGOUT, user=user, description="Déconnexion")


@receiver(user_login_failed)
def on_login_failed(sender, credentials, request, **kwargs):
    username = credentials.get("username", "inconnu")
    log_action(
        AuditAction.LOGIN_FAILED,
        description=f"Tentative de connexion échouée pour « {username} »",
    )
