"""Vues d'inventaire : équipements et services."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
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

from .forms import EquipmentForm, ServiceForm
from .models import Equipment, Service


class EquipmentListView(LoginRequiredMixin, ListView):
    model = Equipment
    template_name = "inventory/equipment_list.html"
    context_object_name = "equipments"
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset().prefetch_related("services")
        query = self.request.GET.get("q", "").strip()
        eq_type = self.request.GET.get("type", "").strip()
        site = self.request.GET.get("site", "").strip()
        if query:
            qs = qs.filter(
                Q(name__icontains=query)
                | Q(ip_address__icontains=query)
                | Q(role__icontains=query)
                | Q(operating_system__icontains=query)
            )
        if eq_type:
            qs = qs.filter(equipment_type=eq_type)
        if site:
            qs = qs.filter(site=site)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["query"] = self.request.GET.get("q", "")
        ctx["type_filter"] = self.request.GET.get("type", "")
        ctx["site_filter"] = self.request.GET.get("site", "")
        return ctx


class EquipmentDetailView(LoginRequiredMixin, DetailView):
    model = Equipment
    template_name = "inventory/equipment_detail.html"
    context_object_name = "equipment"


class EquipmentCreateView(EditorRequiredMixin, CreateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = "inventory/equipment_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(AuditAction.CREATE, instance=self.object, description="Équipement ajouté")
        messages.success(self.request, "Équipement ajouté.")
        return response


class EquipmentUpdateView(EditorRequiredMixin, UpdateView):
    model = Equipment
    form_class = EquipmentForm
    template_name = "inventory/equipment_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(AuditAction.UPDATE, instance=self.object, description="Équipement modifié")
        messages.success(self.request, "Équipement mis à jour.")
        return response


class EquipmentDeleteView(AdminRequiredMixin, DeleteView):
    model = Equipment
    template_name = "inventory/confirm_delete.html"
    success_url = reverse_lazy("inventory:equipment_list")

    def form_valid(self, form):
        log_action(AuditAction.DELETE, instance=self.object, description="Équipement supprimé")
        messages.warning(self.request, "Équipement supprimé.")
        return super().form_valid(form)


class ServiceListView(LoginRequiredMixin, ListView):
    model = Service
    template_name = "inventory/service_list.html"
    context_object_name = "services"
    paginate_by = 25


class ServiceDetailView(LoginRequiredMixin, DetailView):
    model = Service
    template_name = "inventory/service_detail.html"
    context_object_name = "service"


class ServiceCreateView(EditorRequiredMixin, CreateView):
    model = Service
    form_class = ServiceForm
    template_name = "inventory/service_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(AuditAction.CREATE, instance=self.object, description="Service ajouté")
        messages.success(self.request, "Service ajouté.")
        return response


class ServiceUpdateView(EditorRequiredMixin, UpdateView):
    model = Service
    form_class = ServiceForm
    template_name = "inventory/service_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(AuditAction.UPDATE, instance=self.object, description="Service modifié")
        messages.success(self.request, "Service mis à jour.")
        return response


class ServiceDeleteView(AdminRequiredMixin, DeleteView):
    model = Service
    template_name = "inventory/confirm_delete.html"
    success_url = reverse_lazy("inventory:service_list")

    def form_valid(self, form):
        log_action(AuditAction.DELETE, instance=self.object, description="Service supprimé")
        messages.warning(self.request, "Service supprimé.")
        return super().form_valid(form)
