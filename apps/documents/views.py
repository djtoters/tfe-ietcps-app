"""Vues de gestion documentaire."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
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

from .forms import DocumentForm, DocumentVersionForm
from .models import Document, DocumentCategory


class DocumentListView(LoginRequiredMixin, ListView):
    model = Document
    template_name = "documents/document_list.html"
    context_object_name = "documents"
    paginate_by = 25

    def get_queryset(self):
        qs = super().get_queryset().select_related("category", "created_by")
        query = self.request.GET.get("q", "").strip()
        category = self.request.GET.get("category", "").strip()
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(tags__icontains=query)
            )
        if category:
            qs = qs.filter(category__slug=category)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["query"] = self.request.GET.get("q", "")
        ctx["category_filter"] = self.request.GET.get("category", "")
        ctx["categories"] = DocumentCategory.objects.all()
        return ctx


class DocumentDetailView(LoginRequiredMixin, DetailView):
    model = Document
    template_name = "documents/document_detail.html"
    context_object_name = "document"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["version_form"] = DocumentVersionForm()
        return ctx


class DocumentCreateView(EditorRequiredMixin, CreateView):
    model = Document
    form_class = DocumentForm
    template_name = "documents/document_form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        log_action(AuditAction.CREATE, instance=self.object, description="Document créé")
        messages.success(self.request, "Document créé. Vous pouvez ajouter une première version.")
        return response


class DocumentUpdateView(EditorRequiredMixin, UpdateView):
    model = Document
    form_class = DocumentForm
    template_name = "documents/document_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(AuditAction.UPDATE, instance=self.object, description="Document modifié")
        messages.success(self.request, "Document mis à jour.")
        return response


class DocumentDeleteView(AdminRequiredMixin, DeleteView):
    model = Document
    template_name = "documents/confirm_delete.html"
    success_url = reverse_lazy("documents:list")

    def form_valid(self, form):
        log_action(AuditAction.DELETE, instance=self.object, description="Document supprimé")
        messages.warning(self.request, "Document supprimé.")
        return super().form_valid(form)


def add_version(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if not request.user.can_edit:
        messages.error(request, "Votre rôle ne permet pas d'ajouter une version.")
        return redirect(document)
    if request.method == "POST":
        form = DocumentVersionForm(request.POST, request.FILES)
        if form.is_valid():
            version = form.save(commit=False)
            version.document = document
            version.uploaded_by = request.user
            version.save()
            log_action(
                AuditAction.UPDATE, instance=document,
                description=f"Nouvelle version {version.version_label} ajoutée",
            )
            messages.success(request, "Nouvelle version ajoutée.")
    return redirect(document)
