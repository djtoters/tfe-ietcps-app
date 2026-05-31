"""Tableau de bord : vue synthétique de l'état de l'infrastructure."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.views.generic import TemplateView

from apps.documents.models import Document
from apps.incidents.models import (
    Incident,
    IncidentPriority,
    IncidentStatus,
    OPEN_STATUSES,
    Problem,
)
from apps.inventory.models import Criticality, Equipment, Service


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        open_incidents = Incident.objects.filter(status__in=OPEN_STATUSES)

        ctx["open_incidents_count"] = open_incidents.count()
        ctx["critical_incidents_count"] = open_incidents.filter(
            priority=IncidentPriority.CRITICAL
        ).count()
        ctx["resolved_count"] = Incident.objects.filter(
            status=IncidentStatus.RESOLVED
        ).count()
        ctx["unassigned_count"] = open_incidents.filter(assigned_to__isnull=True).count()

        # Répartition par statut.
        status_labels = dict(IncidentStatus.choices)
        by_status = (
            Incident.objects.values("status")
            .annotate(total=Count("id"))
            .order_by("status")
        )
        ctx["incidents_by_status"] = [
            {"label": status_labels.get(row["status"], row["status"]), "total": row["total"]}
            for row in by_status
        ]

        # Répartition par catégorie.
        ctx["incidents_by_category"] = (
            Incident.objects.values("category__name")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        # Répartition par priorité.
        priority_labels = dict(IncidentPriority.choices)
        by_priority = (
            open_incidents.values("priority")
            .annotate(total=Count("id"))
            .order_by("priority")
        )
        ctx["incidents_by_priority"] = [
            {"label": priority_labels.get(row["priority"], row["priority"]), "total": row["total"]}
            for row in by_priority
        ]

        # Inventaire.
        ctx["equipment_count"] = Equipment.objects.count()
        ctx["service_count"] = Service.objects.count()
        ctx["critical_equipments"] = Equipment.objects.filter(
            criticality__in=[Criticality.HIGH, Criticality.CRITICAL]
        ).order_by("-criticality", "name")[:10]

        # Problèmes ouverts.
        ctx["open_problems_count"] = Problem.objects.exclude(
            status__in=["RESOLVED", "CLOSED"]
        ).count()

        # Activité récente.
        ctx["recent_incidents"] = (
            Incident.objects.select_related("category", "assigned_to")
            .order_by("-created_at")[:8]
        )
        ctx["recent_documents"] = (
            Document.objects.select_related("category").order_by("-updated_at")[:6]
        )

        # Éléments nécessitant une action (non assignés ou critiques ouverts).
        ctx["action_needed"] = (
            open_incidents.filter(
                assigned_to__isnull=True
            ).order_by("-priority", "-created_at")[:8]
        )

        return ctx
