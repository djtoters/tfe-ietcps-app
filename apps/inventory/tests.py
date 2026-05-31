"""Tests de l'inventaire : équipements et services.

Scénarios : création d'un équipement, contrôle des droits (un lecteur ne peut
pas créer), recherche/filtre.
"""

from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role, User
from apps.audit.models import AuditAction, AuditLog

from .models import Criticality, Equipment, EquipmentType, Service, ServiceType, Site


class EquipmentTests(TestCase):
    def setUp(self):
        self.tech = User.objects.create_user("tech", password="pwd", role=Role.TECHNICIEN)
        self.reader = User.objects.create_user("lecteur", password="pwd", role=Role.LECTEUR)

    def test_technicien_cree_un_equipement(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            reverse("inventory:equipment_create"),
            {
                "name": "DC-01", "equipment_type": EquipmentType.DC, "site": Site.HOME,
                "ip_address": "192.168.8.250", "vlan": "LAN", "role": "DC principal",
                "operating_system": "Windows Server 2019", "location": "Maison",
                "criticality": Criticality.CRITICAL, "status": "ACTIVE",
                "services": [], "notes": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        eq = Equipment.objects.get(name="DC-01")
        self.assertEqual(eq.ip_address, "192.168.8.250")
        self.assertTrue(eq.is_critical)
        self.assertTrue(
            AuditLog.objects.filter(action=AuditAction.CREATE, target_type="Equipment").exists()
        )

    def test_lecteur_ne_peut_pas_creer(self):
        self.client.force_login(self.reader)
        response = self.client.get(reverse("inventory:equipment_create"))
        self.assertEqual(response.status_code, 403)

    def test_recherche_equipement(self):
        Equipment.objects.create(name="OPNsense", equipment_type=EquipmentType.FIREWALL,
                                 site=Site.HOME, ip_address="192.168.8.1")
        Equipment.objects.create(name="DC-AZURE", equipment_type=EquipmentType.DC,
                                 site=Site.AZURE, ip_address="10.60.20.4")
        self.client.force_login(self.reader)
        response = self.client.get(reverse("inventory:equipment_list"), {"q": "OPN"})
        self.assertContains(response, "OPNsense")
        self.assertNotContains(response, "DC-AZURE")

    def test_filtre_par_site(self):
        Equipment.objects.create(name="VM-WG", equipment_type=EquipmentType.ROUTER, site=Site.AZURE)
        self.client.force_login(self.reader)
        response = self.client.get(reverse("inventory:equipment_list"), {"site": Site.AZURE})
        self.assertContains(response, "VM-WG")


class ServiceTests(TestCase):
    def test_service_critique(self):
        svc = Service.objects.create(
            name="Active Directory", service_type=ServiceType.AD,
            site=Site.HOME, criticality=Criticality.CRITICAL,
        )
        self.assertTrue(svc.is_critical)
        self.assertEqual(str(svc), "Active Directory")
