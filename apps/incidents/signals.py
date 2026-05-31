"""Signaux du module incidents : journalisation des créations.

Les changements de statut / priorité / assignation sont tracés finement dans
les vues (où l'ancienne et la nouvelle valeur sont connues). Ici on se limite
à journaliser les créations d'objets.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.audit.models import AuditAction
from apps.audit.services import log_action

from .models import Incident, IncidentComment, Problem


@receiver(post_save, sender=Incident)
def log_incident_creation(sender, instance, created, **kwargs):
    if created:
        log_action(
            AuditAction.CREATE,
            instance=instance,
            description=f"Incident créé (priorité {instance.get_priority_display()})",
        )


@receiver(post_save, sender=Problem)
def log_problem_creation(sender, instance, created, **kwargs):
    if created:
        log_action(AuditAction.CREATE, instance=instance, description="Problème créé")


@receiver(post_save, sender=IncidentComment)
def log_comment_creation(sender, instance, created, **kwargs):
    if created:
        log_action(
            AuditAction.UPDATE,
            instance=instance.incident,
            description="Commentaire ajouté",
        )
