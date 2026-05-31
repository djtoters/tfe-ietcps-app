"""Tests du module comptes : création d'utilisateur, rôles, authentification.

Scénarios couverts (cf. cahier des charges, section 12) :
* création d'un utilisateur ;
* connexion avec différents rôles ;
* synchronisation rôle <-> groupe ;
* contrôle des droits (accès réservé aux administrateurs).
"""

from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.audit.models import AuditAction, AuditLog

from .models import Role, User


class UserModelTests(TestCase):
    def test_creation_utilisateur_et_role_par_defaut(self):
        """Un utilisateur créé sans rôle est Lecteur par défaut."""
        user = User.objects.create_user(username="jdupont", password="MotDePasse123!")
        self.assertEqual(user.role, Role.LECTEUR)
        self.assertTrue(user.is_lecteur)
        self.assertFalse(user.can_edit)

    def test_role_synchronise_avec_groupe(self):
        """Le signal post_save place l'utilisateur dans le groupe de son rôle."""
        user = User.objects.create_user(
            username="tech1", password="MotDePasse123!", role=Role.TECHNICIEN
        )
        self.assertTrue(user.groups.filter(name=Role.TECHNICIEN).exists())
        # Changement de rôle => changement de groupe.
        user.role = Role.RESPONSABLE
        user.save()
        self.assertTrue(user.groups.filter(name=Role.RESPONSABLE).exists())
        self.assertFalse(user.groups.filter(name=Role.TECHNICIEN).exists())

    def test_proprietes_de_droits(self):
        admin = User.objects.create_user("a", role=Role.ADMIN)
        tech = User.objects.create_user("t", role=Role.TECHNICIEN)
        resp = User.objects.create_user("r", role=Role.RESPONSABLE)
        reader = User.objects.create_user("l", role=Role.LECTEUR)
        self.assertTrue(admin.can_edit and admin.can_validate)
        self.assertTrue(tech.can_edit and not tech.can_validate)
        self.assertTrue(resp.can_validate and not resp.can_edit)
        self.assertFalse(reader.can_edit or reader.can_validate)


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="resp", password="MotDePasse123!", role=Role.RESPONSABLE
        )

    def test_connexion_reussie_est_journalisee(self):
        """Une connexion réussie crée une entrée d'audit LOGIN."""
        ok = self.client.login(username="resp", password="MotDePasse123!")
        self.assertTrue(ok)
        self.assertTrue(
            AuditLog.objects.filter(action=AuditAction.LOGIN, user=self.user).exists()
        )

    def test_echec_connexion_est_journalise(self):
        self.client.login(username="resp", password="mauvais")
        self.assertTrue(AuditLog.objects.filter(action=AuditAction.LOGIN_FAILED).exists())


class UserManagementAccessTests(TestCase):
    """Seul un administrateur peut gérer les utilisateurs."""

    def setUp(self):
        self.admin = User.objects.create_user("admin", password="pwd", role=Role.ADMIN)
        self.reader = User.objects.create_user("lecteur", password="pwd", role=Role.LECTEUR)

    def test_lecteur_ne_peut_pas_acceder_a_la_gestion(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("accounts:user_list"))
        self.assertEqual(response.status_code, 403)

    def test_admin_cree_un_utilisateur(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("accounts:user_create"),
            {
                "username": "nouveau",
                "first_name": "Nou", "last_name": "Veau",
                "email": "n@tfe-ietcps.com",
                "role": Role.TECHNICIEN, "job_title": "", "phone": "",
                "password1": "Complexe-2026!", "password2": "Complexe-2026!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="nouveau").exists())
        self.assertTrue(
            AuditLog.objects.filter(action=AuditAction.CREATE, target_type="User").exists()
        )


class InitRolesCommandTests(TestCase):
    def test_init_roles_cree_les_groupes(self):
        call_command("init_roles")
        for role in Role:
            self.assertTrue(Group.objects.filter(name=role.value).exists())
        admin_group = Group.objects.get(name=Role.ADMIN)
        self.assertGreater(admin_group.permissions.count(), 0)
