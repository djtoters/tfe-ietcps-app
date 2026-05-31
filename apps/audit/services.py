"""Fonction utilitaire de journalisation d'audit.

Toute la couche applicative (vues, signaux) passe par ``log_action`` afin de
centraliser l'écriture du journal et garantir un format homogène.
"""

import logging

from .middleware import get_current_ip, get_current_user
from .models import AuditAction, AuditLog

logger = logging.getLogger("audit")


def log_action(action, instance=None, *, user=None, description="", request=None):
    """Enregistre une action dans le journal d'audit.

    :param action: une valeur de :class:`AuditAction`.
    :param instance: l'objet métier concerné (facultatif).
    :param user: l'utilisateur auteur (sinon déduit de la requête courante).
    :param description: détail libre (ex. ancien -> nouveau statut).
    :param request: requête HTTP (pour récupérer l'IP si besoin).
    """
    if user is None:
        user = get_current_user()
    # Un utilisateur anonyme ne doit pas être stocké comme auteur.
    if user is not None and not getattr(user, "is_authenticated", False):
        user = None

    ip = get_current_ip()
    if ip is None and request is not None:
        ip = request.META.get("REMOTE_ADDR")

    target_type = type(instance).__name__ if instance is not None else ""
    target_id = str(getattr(instance, "pk", "")) if instance is not None else ""
    target_repr = str(instance)[:255] if instance is not None else ""

    entry = AuditLog.objects.create(
        user=user,
        action=action,
        target_type=target_type,
        target_id=target_id,
        target_repr=target_repr,
        description=description,
        ip_address=ip,
    )
    logger.info(
        "audit action=%s user=%s target=%s(%s) %s",
        action,
        user.username if user else "anonyme",
        target_type,
        target_id,
        description,
    )
    return entry
