"""Tests de la gestion documentaire : création, versioning, recherche, droits."""

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role, User
from apps.audit.models import AuditAction, AuditLog

from .models import Document, DocumentCategory


class DocumentTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin", password="pwd", role=Role.ADMIN)
        self.reader = User.objects.create_user("lecteur", password="pwd", role=Role.LECTEUR)
        self.category = DocumentCategory.objects.create(name="Azure", slug="azure")

    def test_creation_document(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("documents:create"),
            {
                "title": "Recommandations Azure",
                "description": "Advisor, Monitor, coûts, gouvernance.",
                "category": self.category.pk, "tags": "azure, advisor",
                "related_equipment": "", "related_incident": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        doc = Document.objects.get(title="Recommandations Azure")
        self.assertEqual(doc.created_by, self.admin)
        self.assertTrue(
            AuditLog.objects.filter(action=AuditAction.CREATE, target_type="Document").exists()
        )

    def test_ajout_version_avec_fichier(self):
        doc = Document.objects.create(
            title="Procédure backup", category=self.category, created_by=self.admin
        )
        self.client.force_login(self.admin)
        fichier = SimpleUploadedFile("proc.txt", b"contenu de la procedure")
        self.client.post(
            reverse("documents:add_version", args=[doc.pk]),
            {"version_label": "1.0", "file": fichier, "notes": "Version initiale"},
        )
        self.assertEqual(doc.versions.count(), 1)
        self.assertEqual(doc.latest_version.version_label, "1.0")

    def test_lecteur_ne_peut_pas_creer(self):
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(reverse("documents:create")).status_code, 403)

    def test_recherche_document(self):
        Document.objects.create(title="Schéma réseau", category=self.category,
                                created_by=self.admin, tags="vlan, wireguard")
        Document.objects.create(title="Procédure AD", category=self.category,
                                created_by=self.admin, tags="ad")
        self.client.force_login(self.reader)
        response = self.client.get(reverse("documents:list"), {"q": "wireguard"})
        self.assertContains(response, "Schéma réseau")
        self.assertNotContains(response, "Procédure AD")
