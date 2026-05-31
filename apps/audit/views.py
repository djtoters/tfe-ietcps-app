"""Consultation du journal d'audit (lecture seule, réservée admin/responsable)."""

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView

from .models import AuditAction, AuditLog


class AuditLogListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = AuditLog
    template_name = "audit/audit_list.html"
    context_object_name = "entries"
    paginate_by = 50

    def test_func(self):
        user = self.request.user
        return user.is_admin_role or user.is_responsable

    def get_queryset(self):
        qs = super().get_queryset().select_related("user")
        action = self.request.GET.get("action", "").strip()
        user_q = self.request.GET.get("user", "").strip()
        if action:
            qs = qs.filter(action=action)
        if user_q:
            qs = qs.filter(user__username__icontains=user_q)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["action_choices"] = AuditAction.choices
        ctx["action_filter"] = self.request.GET.get("action", "")
        ctx["user_filter"] = self.request.GET.get("user", "")
        return ctx
