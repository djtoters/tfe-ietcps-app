# 09 — Choix techniques

Ce document justifie les principaux choix d'architecture et de technologie.

## 1. Python / Django

| Critère | Justification |
|---|---|
| Productivité | Framework « batteries included » : ORM, migrations, authentification, permissions, interface d'administration fournis nativement. |
| Sécurité | Protections intégrées (CSRF, XSS, injection SQL via l'ORM, hachage des mots de passe, validation). |
| Adéquation TFE | Permet de démontrer une vraie logique métier (modèles, relations, droits) sans réinventer l'infrastructure technique. |
| Documentation | Écosystème mûr et très documenté, facilitant la reprise du projet. |

## 2. PostgreSQL (production) / SQLite (développement)

- **PostgreSQL** : SGBD relationnel robuste, adapté à un usage multi-utilisateur
  et à la production.
- **SQLite** en développement : aucun service à installer, démarrage immédiat.
- Le basculement se fait par une simple variable d'environnement
  (`DJANGO_DB_ENGINE`), sans modification du code.

## 3. Templates Django + Bootstrap (pas de SPA)

- Rendu côté serveur : plus simple à développer, à sécuriser et à **démontrer**
  devant un jury qu'une architecture SPA + API séparée.
- Bootstrap 5 : interface propre et responsive sans dépendance de build (CDN).
- Périmètre maîtrisable dans le temps imparti (éviter le sur-dimensionnement).

## 4. Gestion des rôles : champ `role` + groupes Django

- Le champ `User.role` exprime le **rôle métier** (lisible, simple à filtrer).
- Un **signal** synchronise l'utilisateur avec le **groupe Django** homonyme,
  qui porte les permissions effectives.
- Avantage : double mécanisme (mixins de vue *et* permissions Django) appliquant
  le **moindre privilège**, tout en restant compréhensible.

## 5. Journalisation d'audit centralisée

- Un modèle `AuditLog` immuable + une fonction unique `log_action()` garantissent
  un format homogène.
- Un **middleware** (`CurrentUserMiddleware`) expose l'utilisateur et l'IP
  courants aux signaux exécutés hors requête, sans coupler la couche métier à HTTP.
- Les connexions/déconnexions/échecs sont captés via les **signaux d'auth** Django.

## 6. Architecture en applications (`apps/`)

Séparation par domaine fonctionnel : `accounts`, `inventory`, `incidents`,
`documents`, `audit`, `dashboard`. Avantages : responsabilités claires, tests
ciblés, évolutivité.

## 7. Configuration par variables d'environnement

- `python-dotenv` lit un fichier `.env` (exclu du dépôt).
- **Aucun secret dans le code** : clé secrète, identifiants de base de données et
  réglages de sécurité proviennent de l'environnement.
- Durcissement automatique de la sécurité dès que `DEBUG=False`.

## 8. Liaison directe à l'infrastructure

Le modèle de données reflète l'infrastructure réelle (sites Maison/Azure/VPN,
équipements DC-01, OPNsense, VM WireGuard, DC Azure ; services AD, DNS, DHCP,
VPN, sauvegarde, supervision). Les incidents et documents se rattachent aux
équipements/services, faisant de l'application un véritable **outil
d'exploitation**, et non un CRUD générique.

## 9. Tests automatisés

Le framework de test de Django (base de test isolée) couvre les scénarios du
cahier des charges (rôles, cycle de vie des incidents, audit, recherche…),
garantissant la non-régression. Voir [10 — Tests](10-tests.md).

## 10. Choix volontairement écartés (pour rester dans le périmètre)

- Authentification LDAP/AD : prévue en **extension future** (cf. [11](11-limites-et-ameliorations.md)).
- API REST / SPA : non nécessaires au périmètre minimal.
- Imports automatiques (CSV, PowerShell, PRTG) : documentés comme évolutions
  possibles, non développés.
