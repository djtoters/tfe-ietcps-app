# 10 — Tests

Les tests sont automatisés avec le framework de test de Django (base de données
de test isolée, recréée à chaque exécution).

## 1. Exécuter les tests

```bash
source .venv/bin/activate
python manage.py test                 # tous les tests
python manage.py test apps.incidents  # une application
python manage.py test --verbosity=2   # mode détaillé
```

Résultat attendu : **`OK` — 34 tests**.

## 2. Couverture des scénarios (cahier des charges § 12)

| Scénario attendu | Test correspondant |
|---|---|
| Création d'un utilisateur | `accounts.UserManagementAccessTests.test_admin_cree_un_utilisateur` |
| Connexion avec différents rôles | `accounts.AuthenticationTests`, tests d'accès par rôle dans chaque app |
| Synchronisation rôle ↔ groupe | `accounts.UserModelTests.test_role_synchronise_avec_groupe` |
| Création d'un équipement | `inventory.EquipmentTests.test_technicien_cree_un_equipement` |
| Création d'un incident | `incidents.IncidentCreationTests.test_technicien_cree_un_incident_lie_a_un_equipement` |
| Modification du statut d'un incident | `incidents.IncidentWorkflowTests.test_changement_de_statut_cree_historique_et_audit` |
| Date de résolution automatique | `incidents.IncidentWorkflowTests.test_passage_resolu_renseigne_date_de_resolution` |
| Assignation d'un incident | `incidents.IncidentWorkflowTests.test_assignation_incident` |
| Liaison incident ↔ équipement | `incidents.IncidentCreationTests` (champ `equipment`) |
| Ajout d'un commentaire | `incidents.IncidentWorkflowTests.test_ajout_commentaire` |
| Consultation de l'historique | `incidents.IncidentWorkflowTests.test_consultation_historique_dans_la_page` |
| Ajout d'un document | `documents.DocumentTests.test_creation_document` |
| Versioning d'un document | `documents.DocumentTests.test_ajout_version_avec_fichier` |
| Recherche dans les incidents | `incidents.IncidentSearchTests.test_recherche_et_filtre` |
| Recherche dans les documents | `documents.DocumentTests.test_recherche_document` |
| Recherche / filtre équipements | `inventory.EquipmentTests.test_recherche_equipement`, `test_filtre_par_site` |
| Vérification des droits selon le rôle | tests `*_ne_peut_pas_*` et `*_refuses` (accès 403) dans chaque app |
| Clôture réservée aux valideurs | `incidents.IncidentWorkflowTests.test_technicien_ne_peut_pas_cloturer`, `test_responsable_peut_cloturer` |
| Journalisation d'audit | `audit.AuditServiceTests`, vérifications `AuditLog` dans les autres tests |
| Restriction d'accès au journal d'audit | `audit.AuditAccessTests` |
| Chargement du jeu de données de démo | `dashboard.SeedDemoCommandTests` |
| Accès au tableau de bord | `dashboard.DashboardTests` |

## 3. Organisation des tests

Chaque application porte ses tests dans `apps/<app>/tests.py` :

- `apps/accounts/tests.py` — utilisateurs, rôles, authentification, `init_roles`.
- `apps/inventory/tests.py` — équipements, services, droits, recherche.
- `apps/incidents/tests.py` — cycle de vie, historique, assignation, droits.
- `apps/documents/tests.py` — documents, versions, recherche, droits.
- `apps/audit/tests.py` — journalisation et restriction d'accès.
- `apps/dashboard/tests.py` — tableau de bord et commande `seed_demo`.

## 4. Tests manuels complémentaires (démonstration)

En complément des tests automatisés, le scénario de démonstration suivant peut
être déroulé devant le jury :

1. Charger les données de démo (`seed_demo`).
2. Se connecter en **lecteur** : vérifier l'absence de boutons de création et le
   refus (403) sur `/incidents/nouveau/`.
3. Se connecter en **technicien** : créer un incident, l'assigner, changer son
   statut, ajouter un commentaire et une pièce jointe.
4. Se connecter en **responsable** : clôturer l'incident, consulter le journal
   d'audit.
5. Se connecter en **admin** : créer un utilisateur, consulter l'admin Django.
6. Tester une **sauvegarde / restauration** de la base (cf. [07](07-sauvegarde-restauration.md)).

## 5. Contrôle de sécurité du déploiement

```bash
python manage.py check --deploy
```

À exécuter avec `DEBUG=False` pour valider les réglages de sécurité avant mise
en production.
