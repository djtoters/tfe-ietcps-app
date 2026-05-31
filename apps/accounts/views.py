"""Vues d'authentification et de gestion des utilisateurs."""

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.audit.models import AuditAction
from apps.audit.services import log_action

from .forms import LoginForm, UserCreateForm, UserUpdateForm
from .mixins import AdminRequiredMixin
from .models import User


class AppLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class AppLogoutView(LogoutView):
    pass


class ProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = "accounts/profile.html"
    context_object_name = "profile_user"

    def get_object(self, queryset=None):
        return self.request.user


class UserListView(AdminRequiredMixin, ListView):
    model = User
    template_name = "accounts/user_list.html"
    context_object_name = "users"
    paginate_by = 25


class UserCreateView(AdminRequiredMixin, CreateView):
    model = User
    form_class = UserCreateForm
    template_name = "accounts/user_form.html"
    success_url = reverse_lazy("accounts:user_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(
            AuditAction.CREATE, instance=self.object,
            description=f"Création de l'utilisateur (rôle {self.object.get_role_display()})",
        )
        messages.success(self.request, "Utilisateur créé avec succès.")
        return response


class UserUpdateView(AdminRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = "accounts/user_form.html"
    success_url = reverse_lazy("accounts:user_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(
            AuditAction.UPDATE, instance=self.object,
            description="Modification du compte utilisateur",
        )
        messages.success(self.request, "Utilisateur mis à jour.")
        return response


def change_password(request, pk=None):
    """Changement de mot de passe (par l'admin ou par l'utilisateur lui-même)."""
    if pk and request.user.is_admin_role:
        target = get_object_or_404(User, pk=pk)
    else:
        target = request.user

    if request.method == "POST":
        form = SetPasswordForm(target, request.POST)
        if form.is_valid():
            form.save()
            if target == request.user:
                update_session_auth_hash(request, target)
            log_action(
                AuditAction.UPDATE, instance=target,
                description="Changement de mot de passe",
            )
            messages.success(request, "Mot de passe mis à jour.")
            return redirect("accounts:profile")
    else:
        form = SetPasswordForm(target)

    for field in form.fields.values():
        field.widget.attrs["class"] = "form-control"
    return render(request, "accounts/password_form.html", {"form": form, "target": target})
