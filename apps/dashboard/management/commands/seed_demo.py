"""Jeu de données de démonstration aligné sur l'infrastructure du TFE.

Crée des rôles, des utilisateurs de test, l'inventaire (équipements/services)
correspondant à l'infrastructure hybride Maison <-> Azure, des incidents
représentatifs, un problème récurrent et des documents techniques.

Usage :
    python manage.py seed_demo            # crée les données si absentes
    python manage.py seed_demo --reset    # purge les données métier puis recrée

ATTENTION : les mots de passe ci-dessous sont des mots de passe de DÉMO,
à ne jamais utiliser en production (cf. documentation sécurité).
"""

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import Role, User
from apps.documents.models import Document, DocumentCategory, DocumentVersion
from apps.incidents.models import (
    Incident,
    IncidentCategory,
    IncidentComment,
    IncidentHistory,
    IncidentPriority,
    IncidentStatus,
    Problem,
    ProblemStatus,
)
from apps.inventory.models import (
    Criticality,
    Equipment,
    EquipmentType,
    OperationalStatus,
    Service,
    ServiceType,
    Site,
)

DEMO_PASSWORD = "InfraOps-2026!"

INCIDENT_CATEGORIES = [
    "Réseau", "Serveur", "Sauvegarde", "Sécurité",
    "Azure", "Active Directory", "VPN",
]

DOCUMENT_CATEGORIES = [
    "Réseau", "Active Directory", "Sécurité", "Sauvegarde",
    "Azure", "Supervision", "Procédures", "Schémas",
]


class Command(BaseCommand):
    help = "Charge un jeu de données de démonstration aligné sur l'infrastructure."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset", action="store_true",
            help="Purge les données métier avant de recréer le jeu de démo.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        call_command("init_roles")

        if options["reset"]:
            self.stdout.write("Purge des données métier…")
            for model in (
                IncidentHistory, IncidentComment, Incident, Problem,
                DocumentVersion, Document, Equipment, Service,
            ):
                model.objects.all().delete()

        users = self._create_users()
        inc_cats = self._create_categories(IncidentCategory, INCIDENT_CATEGORIES)
        doc_cats = self._create_categories(DocumentCategory, DOCUMENT_CATEGORIES)
        services = self._create_services()
        equipments = self._create_equipment(services)
        self._create_incidents(users, inc_cats, equipments, services)
        self._create_documents(users, doc_cats, equipments)

        self.stdout.write(self.style.SUCCESS("\nJeu de données de démonstration chargé."))
        self.stdout.write("Comptes de test (mot de passe : %s) :" % DEMO_PASSWORD)
        for username, role in [
            ("admin", "Administrateur"),
            ("tech", "Technicien"),
            ("resp", "Responsable"),
            ("lecteur", "Lecteur"),
        ]:
            self.stdout.write(f"  - {username} / {DEMO_PASSWORD}  ({role})")

    # ------------------------------------------------------------------ #

    def _create_users(self):
        specs = [
            ("admin", "Alice", "Admin", Role.ADMIN, True),
            ("tech", "Tom", "Technicien", Role.TECHNICIEN, False),
            ("resp", "Rita", "Responsable", Role.RESPONSABLE, False),
            ("lecteur", "Léo", "Lecteur", Role.LECTEUR, False),
        ]
        users = {}
        for username, first, last, role, is_super in specs:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first, "last_name": last,
                    "email": f"{username}@tfe-ietcps.com",
                    "role": role, "is_staff": is_super, "is_superuser": is_super,
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            users[username] = user
        return users

    def _create_categories(self, model, names):
        cats = {}
        for name in names:
            obj, _ = model.objects.get_or_create(
                name=name, defaults={"slug": slugify(name)}
            )
            cats[name] = obj
        return cats

    def _create_services(self):
        data = [
            ("Active Directory tfe-ietcps.com", ServiceType.AD, Site.HOME, Criticality.CRITICAL,
             "Domaine Active Directory principal, DC-01 (192.168.8.250)."),
            ("DNS interne", ServiceType.DNS, Site.HOME, Criticality.CRITICAL,
             "Résolution DNS du domaine, hébergée sur DC-01."),
            ("DHCP LAN maison", ServiceType.DHCP, Site.HOME, Criticality.HIGH,
             "Attribution d'adresses sur 192.168.8.0/24."),
            ("VPN WireGuard S2S", ServiceType.VPN, Site.VPN, Criticality.CRITICAL,
             "Tunnel site-to-site 10.250.0.0/30 entre OPNsense et la VM Azure (UDP 51840)."),
            ("Sauvegardes", ServiceType.BACKUP, Site.HOME, Criticality.HIGH,
             "Sauvegarde des serveurs et de l'état système."),
            ("Supervision PRTG", ServiceType.MONITORING, Site.HOME, Criticality.MEDIUM,
             "Supervision réseau et serveurs via PRTG."),
        ]
        services = {}
        for name, stype, site, crit, desc in data:
            obj, _ = Service.objects.get_or_create(
                name=name,
                defaults={"service_type": stype, "site": site,
                          "criticality": crit, "description": desc},
            )
            services[name] = obj
        return services

    def _create_equipment(self, services):
        data = [
            dict(name="DC-01", equipment_type=EquipmentType.DC, site=Site.HOME,
                 ip_address="192.168.8.250", vlan="LAN 192.168.8.0/24",
                 role="Contrôleur de domaine principal", operating_system="Windows Server 2019",
                 location="Site maison", criticality=Criticality.CRITICAL,
                 notes="DC principal du domaine tfe-ietcps.com. Migration prévue vers Windows Server 2025.",
                 svc=["Active Directory tfe-ietcps.com", "DNS interne", "DHCP LAN maison"]),
            dict(name="OPNsense", equipment_type=EquipmentType.FIREWALL, site=Site.HOME,
                 ip_address="192.168.8.1", vlan="LAN 192.168.8.0/24",
                 role="Pare-feu / routeur / endpoint WireGuard", operating_system="OPNsense",
                 location="Site maison", criticality=Criticality.CRITICAL,
                 notes="WireGuard S2S : 10.250.0.2/30, port UDP 51840. IP publique fixe.",
                 svc=["VPN WireGuard S2S"]),
            dict(name="VM-TFE-IETCPS-WG-01", equipment_type=EquipmentType.ROUTER, site=Site.AZURE,
                 ip_address="10.60.10.4", vlan="Subnet-VPN 10.60.10.0/24",
                 role="Passerelle WireGuard / routeur Azure <-> LAN", operating_system="Ubuntu Server",
                 location="Azure West Europe (RG-TFE-IETCPS)", criticality=Criticality.CRITICAL,
                 notes="WG : 10.250.0.1/30. IP forwarding activé. IP privée statique requise (route table).",
                 svc=["VPN WireGuard S2S"]),
            dict(name="DC-AZURE-TFE-IETCPS", equipment_type=EquipmentType.DC, site=Site.AZURE,
                 ip_address="10.60.20.4", vlan="Subnet-Servers 10.60.20.0/24",
                 role="Second contrôleur de domaine (redondance AD)", operating_system="Windows Server 2022",
                 location="Azure West Europe (RG-TFE-IETCPS)", criticality=Criticality.HIGH,
                 status=OperationalStatus.PLANNED,
                 notes="À promouvoir comme DC secondaire. DNS principal -> 192.168.8.250.",
                 svc=["Active Directory tfe-ietcps.com"]),
        ]
        equipments = {}
        for spec in data:
            svc_names = spec.pop("svc", [])
            name = spec.pop("name")
            obj, created = Equipment.objects.get_or_create(name=name, defaults=spec)
            if created and svc_names:
                obj.services.set([services[s] for s in svc_names if s in services])
            equipments[name] = obj
        return equipments

    def _create_incidents(self, users, cats, equipments, services):
        if Incident.objects.exists():
            return

        problem = Problem.objects.create(
            title="Instabilité intermittente du tunnel WireGuard S2S",
            description="Le tunnel WireGuard entre OPNsense et la VM Azure se coupe par intermittence, "
                        "impactant la réplication AD vers le futur DC Azure.",
            probable_cause="Absence de PersistentKeepalive côté un des peers / IP publique maison dynamique.",
            workaround="Forcer PersistentKeepalive = 25 et redémarrer wg-quick@wg-s2s.",
            permanent_solution="Fiabiliser l'IP publique et surveiller le tunnel via PRTG.",
            status=ProblemStatus.WORKAROUND,
            created_by=users["resp"],
        )

        incidents = [
            dict(title="Perte de connectivité vers DC-AZURE-TFE-IETCPS",
                 description="Depuis DC-01, plus de ping vers 10.60.20.4. Le tunnel WireGuard semble down.",
                 category="VPN", priority=IncidentPriority.CRITICAL, status=IncidentStatus.IN_PROGRESS,
                 equipment="VM-TFE-IETCPS-WG-01", service="VPN WireGuard S2S",
                 assigned="tech", problem=problem),
            dict(title="Réplication AD bloquée vers Azure",
                 description="La promotion du DC Azure échoue : résolution DNS du domaine KO via le tunnel.",
                 category="Active Directory", priority=IncidentPriority.HIGH, status=IncidentStatus.ON_HOLD,
                 equipment="DC-AZURE-TFE-IETCPS", service="Active Directory tfe-ietcps.com",
                 assigned="tech", problem=problem),
            dict(title="Alertes PRTG sur la charge CPU de DC-01",
                 description="PRTG remonte des pics CPU récurrents sur DC-01 en soirée.",
                 category="Serveur", priority=IncidentPriority.MEDIUM, status=IncidentStatus.NEW,
                 equipment="DC-01", service="Supervision PRTG", assigned=None, problem=None),
            dict(title="Règle NSG trop permissive sur la VM WireGuard",
                 description="Le NSG autorise Any depuis Internet ; à durcir après validation.",
                 category="Sécurité", priority=IncidentPriority.HIGH, status=IncidentStatus.NEW,
                 equipment="VM-TFE-IETCPS-WG-01", service=None, assigned=None, problem=None),
            dict(title="Échec de la dernière sauvegarde planifiée",
                 description="Le job de sauvegarde de nuit s'est terminé en erreur.",
                 category="Sauvegarde", priority=IncidentPriority.MEDIUM, status=IncidentStatus.RESOLVED,
                 equipment="DC-01", service="Sauvegardes", assigned="tech", problem=None,
                 resolution="Espace disque insuffisant libéré ; sauvegarde relancée avec succès."),
        ]

        for spec in incidents:
            inc = Incident.objects.create(
                title=spec["title"], description=spec["description"],
                category=cats[spec["category"]], priority=spec["priority"],
                status=spec["status"],
                equipment=equipments.get(spec["equipment"]) if spec.get("equipment") else None,
                service=services.get(spec["service"]) if spec.get("service") else None,
                problem=spec.get("problem"),
                assigned_to=users.get(spec["assigned"]) if spec.get("assigned") else None,
                created_by=users["tech"],
                resolution=spec.get("resolution", ""),
            )
            inc.apply_status_side_effects()
            inc.save()
            IncidentHistory.objects.create(
                incident=inc, user=users["tech"], field="création",
                old_value="", new_value="Incident créé",
            )
            if inc.status != IncidentStatus.NEW:
                IncidentHistory.objects.create(
                    incident=inc, user=users["tech"], field="statut",
                    old_value="Nouveau", new_value=inc.get_status_display(),
                )
            if inc.assigned_to:
                IncidentComment.objects.create(
                    incident=inc, author=users["tech"],
                    body="Prise en charge en cours, investigation côté tunnel WireGuard.",
                )

    def _create_documents(self, users, cats, equipments):
        if Document.objects.exists():
            return
        docs = [
            ("Schéma de l'infrastructure hybride Maison ↔ Azure", "Schémas",
             "Vue d'ensemble : LAN 192.168.8.0/24, tunnel WireGuard 10.250.0.0/30, VNet Azure 10.60.0.0/16.",
             "infrastructure, azure, wireguard, vlan"),
            ("Procédure : promotion du DC secondaire dans Azure", "Active Directory",
             "Étapes pour joindre DC-AZURE-TFE-IETCPS au domaine et le promouvoir comme DC secondaire.",
             "ad, dc, replication, dns"),
            ("Configuration WireGuard site-to-site (OPNsense / Ubuntu)", "Réseau",
             "Paramètres du tunnel S2S, AllowedIPs, routage bidirectionnel sans NAT pour AD.",
             "wireguard, vpn, opnsense, routage"),
            ("Durcissement des règles NSG et OPNsense", "Sécurité",
             "Ports AD à ouvrir (DNS, Kerberos, LDAP, SMB, RPC) et restriction des règles Any.",
             "securite, nsg, firewall, ports"),
            ("Recommandations Azure (Advisor, Monitor, coûts, gouvernance)", "Azure",
             "Synthèse des recommandations Azure Advisor/Monitor, suivi des coûts et bonnes pratiques de "
             "gouvernance cloud. Document de référence pour le volet Azure du TFE.",
             "azure, advisor, monitor, couts, gouvernance, sentinel"),
            ("Procédure de sauvegarde et restauration", "Sauvegarde",
             "Stratégie de sauvegarde des serveurs et procédure de restauration.",
             "sauvegarde, restauration, backup"),
        ]
        for title, cat, desc, tags in docs:
            doc = Document.objects.create(
                title=title, category=cats[cat], description=desc,
                tags=tags, created_by=users["admin"],
            )
            DocumentVersion.objects.create(
                document=doc, version_label="1.0",
                notes="Version initiale.", uploaded_by=users["admin"],
            )
        # Lier le schéma à un équipement clé pour la démonstration.
        schema = Document.objects.filter(title__startswith="Schéma").first()
        if schema and "VM-TFE-IETCPS-WG-01" in equipments:
            schema.related_equipment = equipments["VM-TFE-IETCPS-WG-01"]
            schema.save()
