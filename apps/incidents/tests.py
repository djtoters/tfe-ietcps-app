"""Tests des incidents : cycle de vie, historique, assignation, droits.

Scénarios (cf. cahier des charges, section 12) :
* création d'un incident ;
* modification du statut (avec historique + audit + date de résolution) ;
* assignation d'un incident ;
* liaison d'un incident à un équipement ;
* ajout d'un commentaire ;
* consultation de l'historique ;
* recherche dans les incidents ;
* vérification des droits (clôture réservée aux valideurs).
"""

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import Role, User
from apps.audit.models import AuditAction, AuditLog
from apps.inventory.models import Equipment, EquipmentType, Site

from .models import (
    Incident,
    IncidentCategory,
    IncidentHistory,
    IncidentPriority,
    IncidentStatus,
)


class IncidentBaseTest(TestCase):
    def setUp(self):
        self.tech = User.objects.create_user("tech", password="pwd", role=Role.TECHNICIEN)
        self.resp = User.objects.create_user("resp", password="pwd", role=Role.RESPONSABLE)
        self.reader = User.objects.create_user("lecteur", password="pwd", role=Role.LECTEUR)
        self.category = IncidentCategory.objects.create(name="VPN", slug="vpn")
        self.equipment = Equipment.objects.create(
            name="VM-TFE-IETCPS-WG-01", equipment_type=EquipmentType.ROUTER,
            site=Site.AZURE, ip_address="10.60.10.4",
        )


class IncidentCreationTests(IncidentBaseTest):
    def test_technicien_cree_un_incident_lie_a_un_equipement(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            reverse("incidents:incident_create"),
            {
                "title": "Tunnel WireGuard down",
                "description": "Plus de connectivité Azure <-> LAN.",
                "category": self.category.pk,
                "priority": IncidentPriority.CRITICAL,
                "equipment": self.equipment.pk,
                "service": "", "problem": "", "assigned_to": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        inc = Incident.objects.get(title="Tunnel WireGuard down")
        # Liaison à l'équipement.
        self.assertEqual(inc.equipment, self.equipment)
        # created_by renseigné automatiquement.
        self.assertEqual(inc.created_by, self.tech)
        # Audit + historique de création.
        self.assertTrue(
            AuditLog.objects.filter(action=AuditAction.CREATE, target_type="Incident").exists()
        )
        self.assertTrue(inc.history.filter(field="création").exists())

    def test_lecteur_ne_peut_pas_creer(self):
        self.client.force_login(self.reader)
        self.assertEqual(
            self.client.get(reverse("incidents:incident_create")).status_code, 403
        )


class IncidentWorkflowTests(IncidentBaseTest):
    def _make_incident(self, status=IncidentStatus.NEW):
        return Incident.objects.create(
            title="Incident test", description="...", category=self.category,
            priority=IncidentPriority.HIGH, status=status, created_by=self.tech,
        )

    def test_changement_de_statut_cree_historique_et_audit(self):
        inc = self._make_incident()
        self.client.force_login(self.tech)
        response = self.client.post(
            reverse("incidents:incident_status", args=[inc.pk]),
            {"status": IncidentStatus.IN_PROGRESS, "resolution": ""},
        )
        self.assertEqual(response.status_code, 302)
        inc.refresh_from_db()
        self.assertEqual(inc.status, IncidentStatus.IN_PROGRESS)
        self.assertTrue(inc.history.filter(field="statut").exists())
        self.assertTrue(
            AuditLog.objects.filter(action=AuditAction.STATUS_CHANGE).exists()
        )

    def test_passage_resolu_renseigne_date_de_resolution(self):
        inc = self._make_incident(status=IncidentStatus.IN_PROGRESS)
        self.client.force_login(self.tech)
        self.client.post(
            reverse("incidents:incident_status", args=[inc.pk]),
            {"status": IncidentStatus.RESOLVED, "resolution": "Tunnel relancé."},
        )
        inc.refresh_from_db()
        self.assertEqual(inc.status, IncidentStatus.RESOLVED)
        self.assertIsNotNone(inc.resolved_at)
        self.assertEqual(inc.resolution, "Tunnel relancé.")

    def test_technicien_ne_peut_pas_cloturer(self):
        """La clôture est réservée aux valideurs (responsable/admin)."""
        inc = self._make_incident(status=IncidentStatus.RESOLVED)
        self.client.force_login(self.tech)
        self.client.post(
            reverse("incidents:incident_status", args=[inc.pk]),
            {"status": IncidentStatus.CLOSED, "resolution": "ok"},
        )
        inc.refresh_from_db()
        self.assertNotEqual(inc.status, IncidentStatus.CLOSED)

    def test_responsable_peut_cloturer(self):
        inc = self._make_incident(status=IncidentStatus.RESOLVED)
        self.client.force_login(self.resp)
        self.client.post(
            reverse("incidents:incident_status", args=[inc.pk]),
            {"status": IncidentStatus.CLOSED, "resolution": "ok"},
        )
        inc.refresh_from_db()
        self.assertEqual(inc.status, IncidentStatus.CLOSED)
        self.assertIsNotNone(inc.closed_at)

    def test_assignation_incident(self):
        inc = self._make_incident()
        self.client.force_login(self.tech)
        self.client.post(
            reverse("incidents:incident_assign", args=[inc.pk]),
            {"assigned_to": self.tech.pk},
        )
        inc.refresh_from_db()
        self.assertEqual(inc.assigned_to, self.tech)
        self.assertTrue(inc.history.filter(field="assignation").exists())
        self.assertTrue(AuditLog.objects.filter(action=AuditAction.ASSIGN).exists())

    def test_ajout_commentaire(self):
        inc = self._make_incident()
        self.client.force_login(self.tech)
        self.client.post(
            reverse("incidents:incident_comment", args=[inc.pk]),
            {"body": "Investigation en cours."},
        )
        self.assertEqual(inc.comments.count(), 1)
        self.assertEqual(inc.comments.first().author, self.tech)

    def test_consultation_historique_dans_la_page(self):
        inc = self._make_incident()
        IncidentHistory.objects.create(
            incident=inc, user=self.tech, field="statut",
            old_value="Nouveau", new_value="En cours",
        )
        self.client.force_login(self.reader)
        response = self.client.get(reverse("incidents:incident_detail", args=[inc.pk]))
        self.assertContains(response, "Nouveau")
        self.assertContains(response, "En cours")


class IncidentSearchTests(IncidentBaseTest):
    def test_recherche_et_filtre(self):
        Incident.objects.create(title="Souci DNS", description="resolution KO",
                                category=self.category, created_by=self.tech)
        Incident.objects.create(title="Souci sauvegarde", description="job en erreur",
                                category=self.category, priority=IncidentPriority.LOW,
                                created_by=self.tech)
        self.client.force_login(self.reader)
        response = self.client.get(reverse("incidents:incident_list"), {"q": "DNS"})
        self.assertContains(response, "Souci DNS")
        self.assertNotContains(response, "Souci sauvegarde")
