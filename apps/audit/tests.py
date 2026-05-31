"""Tests du journal d'audit : journalisation et restriction d'accès."""

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role, User

from .models import AuditAction, AuditLog
from .services import log_action


class AuditServiceTests(TestCase):
    def test_log_action_cree_une_entree(self):
        user = User.objects.create_user("tech", password="pwd", role=Role.TECHNICIEN)
        entry = log_action(AuditAction.UPDATE, instance=user, user=user, description="test")
        self.assertEqual(entry.action, AuditAction.UPDATE)
        self.assertEqual(entry.user, user)
        self.assertEqual(entry.target_type, "User")
        self.assertEqual(AuditLog.objects.count(), 1)

    def test_utilisateur_anonyme_non_enregistre_comme_auteur(self):
        entry = log_action(AuditAction.LOGIN_FAILED, description="échec")
        self.assertIsNone(entry.user)


class AuditAccessTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin", password="pwd", role=Role.ADMIN)
        self.resp = User.objects.create_user("resp", password="pwd", role=Role.RESPONSABLE)
        self.tech = User.objects.create_user("tech", password="pwd", role=Role.TECHNICIEN)
        self.reader = User.objects.create_user("lecteur", password="pwd", role=Role.LECTEUR)

    def test_admin_et_responsable_accedent_au_journal(self):
        for user in (self.admin, self.resp):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse("audit:list")).status_code, 200)

    def test_technicien_et_lecteur_sont_refuses(self):
        for user in (self.tech, self.reader):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse("audit:list")).status_code, 403)
