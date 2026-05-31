"""Filtres d'affichage pour les incidents (badges colorés)."""

from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def priority_badge(incident):
    return mark_safe(
        f'<span class="badge badge-prio-{incident.priority}">'
        f"{incident.get_priority_display()}</span>"
    )


@register.filter
def status_badge(incident):
    return mark_safe(
        f'<span class="badge badge-status-{incident.status}">'
        f"{incident.get_status_display()}</span>"
    )


@register.filter
def criticality_badge(obj):
    mapping = {
        "LOW": "secondary",
        "MEDIUM": "primary",
        "HIGH": "warning text-dark",
        "CRITICAL": "danger",
    }
    color = mapping.get(obj.criticality, "secondary")
    return mark_safe(
        f'<span class="badge bg-{color}">{obj.get_criticality_display()}</span>'
    )
