"""Données injectées dans tous les templates (barre de navigation, badges)."""

from apps.incidents.models import Incident, IncidentStatus


def navigation(request):
    """Expose quelques compteurs utiles à la barre latérale."""
    open_incidents = 0
    if request.user.is_authenticated:
        open_incidents = Incident.objects.exclude(
            status__in=[IncidentStatus.RESOLVED, IncidentStatus.CLOSED]
        ).count()
    return {
        "nav_open_incidents": open_incidents,
        "app_name": "Exploitation Infrastructure TFE-IETCPS",
    }
