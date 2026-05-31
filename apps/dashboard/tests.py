"""Tests du tableau de bord et de la commande de données de démonstration."""

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role, User
from apps.incidents.models import Incident
from apps.inventory.models import Equipment


class DashboardTests(TestCase):
    def test_acces_refuse_sans_authentification(self):
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 302)  # redirection vers connexion

    def test_dashboard_affiche_les_kpi(self):
        User.objects.create_user("lecteur", password="pwd", role=Role.LECTEUR)
        self.client.login(username="lecteur", password="pwd")
        response = self.client.get(reverse("dashboard:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tableau de bord")


class SeedDemoCommandTests(TestCase):
    def test_seed_demo_charge_les_donnees(self):
        call_command("seed_demo")
        self.assertTrue(User.objects.filter(username="admin").exists())
        self.assertTrue(Equipment.objects.filter(name="DC-01").exists())
        self.assertTrue(Incident.objects.exists())
