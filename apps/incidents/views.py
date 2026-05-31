"""Vues des incidents et problèmes."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from apps.accounts.mixins import AdminRequiredMixin, EditorRequiredMixin
from apps.audit.models import AuditAction
from apps.audit.services import log_action

from .forms import (
    IncidentAssignForm,
    IncidentAttachmentForm,
    IncidentCommentForm,
    IncidentForm,
    IncidentStatusForm,
    ProblemForm,
)
from .models import (
    Incident,
    IncidentHistory,
    IncidentStatus,
    Problem,
)


def record_history(incident, user, field, old, new):
    """Crée une entrée d'historique pour un changement de champ."""
    IncidentHistory.objects.create(
        incident=incident,
        user=user if getattr(user, "is_authenticated", False) else None,
        field=field,
        old_value=str(old) if old is not None else "",
        new_value=str(new) if new is not None else "",
    )


# --------------------------------------------------------------------------- #
# Incidents
# --------------------------------------------------------------------------- #

class IncidentListView(LoginRequiredMixin, ListView):
    model = Incident
    template_name = "incidents/incident_list.html"
    context_object_name = "incidents"
    paginate_by = 25

    def get_queryset(self):
        qs = (
            super().get_queryset()
            .select_related("category", "equipment", "service", "assigned_to")
        )
        params = self.request.GET
        query = params.get("q", "").strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        for field in ("status", "priority"):
            value = params.get(field, "").strip()
            if value:
                qs = qs.filter(**{field: value})
        category = params.get("category", "").strip()
        if category:
            qs = qs.filter(category__slug=category)
        if params.get("mine") and self.request.user.is_authenticated:
            qs = qs.filter(assigned_to=self.request.user)
        return qs

    def get_context_data(self, **kwargs):
        from .models import IncidentCategory, IncidentPriority

        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "query": self.request.GET.get("q", ""),
                "status_filter": self.request.GET.get("status", ""),
                "priority_filter": self.request.GET.get("priority", ""),
                "category_filter": self.request.GET.get("category", ""),
                "mine": self.request.GET.get("mine", ""),
                "status_choices": IncidentStatus.choices,
                "priority_choices": IncidentPriority.choices,
                "categories": IncidentCategory.objects.all(),
            }
        )
        return ctx


class IncidentDetailView(LoginRequiredMixin, DetailView):
    model = Incident
    template_name = "incidents/incident_detail.html"
    context_object_name = "incident"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["comment_form"] = IncidentCommentForm()
        ctx["status_form"] = IncidentStatusForm(instance=self.object)
        ctx["assign_form"] = IncidentAssignForm(instance=self.object)
        ctx["attachment_form"] = IncidentAttachmentForm()
        return ctx


class IncidentCreateView(EditorRequiredMixin, CreateView):
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/incident_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        record_history(self.object, self.request.user, "création", "", "Incident créé")
        if self.object.assigned_to:
            log_action(
                AuditAction.ASSIGN, instance=self.object,
                description=f"Assigné à {self.object.assigned_to}",
            )
        messages.success(self.request, "Incident créé.")
        return response


class IncidentUpdateView(EditorRequiredMixin, UpdateView):
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/incident_form.html"

    def form_valid(self, form):
        old = Incident.objects.get(pk=self.object.pk)
        response = super().form_valid(form)
        for field, label in [("priority", "priorité"), ("category", "catégorie")]:
            old_v = getattr(old, field)
            new_v = getattr(self.object, field)
            if old_v != new_v:
                record_history(self.object, self.request.user, label, old_v, new_v)
                if field == "priority":
                    log_action(
                        AuditAction.PRIORITY_CHANGE, instance=self.object,
                        description=f"Priorité {old.get_priority_display()} -> {self.object.get_priority_display()}",
                    )
        log_action(AuditAction.UPDATE, instance=self.object, description="Incident modifié")
        messages.success(self.request, "Incident mis à jour.")
        return response


class IncidentDeleteView(AdminRequiredMixin, DeleteView):
    model = Incident
    template_name = "incidents/confirm_delete.html"
    success_url = reverse_lazy("incidents:incident_list")

    def form_valid(self, form):
        log_action(AuditAction.DELETE, instance=self.object, description="Incident supprimé")
        messages.warning(self.request, "Incident supprimé.")
        return super().form_valid(form)


def add_comment(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    if not request.user.can_edit:
        messages.error(request, "Votre rôle ne permet pas d'ajouter de commentaire.")
        return redirect(incident)
    if request.method == "POST":
        form = IncidentCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.incident = incident
            comment.author = request.user
            comment.save()
            messages.success(request, "Commentaire ajouté.")
    return redirect(incident)


def change_status(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    # Les techniciens font évoluer le statut ; les valideurs (responsable/admin)
    # peuvent en plus clôturer.
    if not (request.user.can_edit or request.user.can_validate):
        messages.error(request, "Action non autorisée pour votre rôle.")
        return redirect(incident)
    # Seuls les valideurs peuvent clôturer.
    if request.method == "POST":
        form = IncidentStatusForm(request.POST, instance=incident)
        if form.is_valid():
            new_status = form.cleaned_data["status"]
            if new_status == IncidentStatus.CLOSED and not request.user.can_validate:
                messages.error(request, "Seul un responsable ou administrateur peut clôturer un incident.")
                return redirect(incident)
            old_status = Incident.objects.get(pk=incident.pk).status
            incident = form.save(commit=False)
            incident.apply_status_side_effects()
            incident.save()
            if old_status != new_status:
                record_history(
                    incident, request.user, "statut",
                    dict(IncidentStatus.choices).get(old_status),
                    incident.get_status_display(),
                )
                log_action(
                    AuditAction.STATUS_CHANGE, instance=incident,
                    description=f"Statut {dict(IncidentStatus.choices).get(old_status)} -> {incident.get_status_display()}",
                )
            messages.success(request, "Statut mis à jour.")
    return redirect(incident)


def assign_incident(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    if not request.user.can_edit:
        messages.error(request, "Action non autorisée pour votre rôle.")
        return redirect(incident)
    if request.method == "POST":
        old_assignee = incident.assigned_to
        form = IncidentAssignForm(request.POST, instance=incident)
        if form.is_valid():
            incident = form.save()
            if old_assignee != incident.assigned_to:
                record_history(
                    incident, request.user, "assignation",
                    old_assignee or "—", incident.assigned_to or "—",
                )
                log_action(
                    AuditAction.ASSIGN, instance=incident,
                    description=f"Assigné à {incident.assigned_to or 'personne'}",
                )
            messages.success(request, "Assignation mise à jour.")
    return redirect(incident)


def add_attachment(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    if not request.user.can_edit:
        messages.error(request, "Action non autorisée pour votre rôle.")
        return redirect(incident)
    if request.method == "POST":
        form = IncidentAttachmentForm(request.POST, request.FILES)
        if form.is_valid():
            attachment = form.save(commit=False)
            attachment.incident = incident
            attachment.uploaded_by = request.user
            attachment.save()
            log_action(AuditAction.UPDATE, instance=incident, description="Pièce jointe ajoutée")
            messages.success(request, "Pièce jointe ajoutée.")
    return redirect(incident)


# --------------------------------------------------------------------------- #
# Problèmes
# --------------------------------------------------------------------------- #

class ProblemListView(LoginRequiredMixin, ListView):
    model = Problem
    template_name = "incidents/problem_list.html"
    context_object_name = "problems"
    paginate_by = 25


class ProblemDetailView(LoginRequiredMixin, DetailView):
    model = Problem
    template_name = "incidents/problem_detail.html"
    context_object_name = "problem"


class ProblemCreateView(EditorRequiredMixin, CreateView):
    model = Problem
    form_class = ProblemForm
    template_name = "incidents/problem_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, "Problème créé.")
        return super().form_valid(form)


class ProblemUpdateView(EditorRequiredMixin, UpdateView):
    model = Problem
    form_class = ProblemForm
    template_name = "incidents/problem_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(AuditAction.UPDATE, instance=self.object, description="Problème modifié")
        messages.success(self.request, "Problème mis à jour.")
        return response


class ProblemDeleteView(AdminRequiredMixin, DeleteView):
    model = Problem
    template_name = "incidents/confirm_delete.html"
    success_url = reverse_lazy("incidents:problem_list")

    def form_valid(self, form):
        log_action(AuditAction.DELETE, instance=self.object, description="Problème supprimé")
        messages.warning(self.request, "Problème supprimé.")
        return super().form_valid(form)
