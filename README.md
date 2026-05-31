# InfraOps TFE-IETCPS

**Application web interne de gestion de l'exploitation de l'infrastructure hybride Maison ↔ Azure.**

Ce projet est le volet applicatif du TFE (Travail de Fin d'Études). Il complète
la partie infrastructure (Active Directory, VPN WireGuard site-to-site, Azure,
OPNsense, supervision PRTG…) par un outil permettant de **centraliser la gestion
opérationnelle** du système d'information : incidents, problèmes récurrents,
équipements et services, documentation technique versionnée, tableau de bord et
journal d'audit.

L'application est pensée pour être hébergée côté « maison » sur le LAN
`192.168.8.0/24`.

---

## Sommaire de la documentation

La documentation complète se trouve dans le dossier [`docs/`](docs/) :

| Document | Contenu |
|---|---|
| [01 — Installation](docs/01-installation.md) | Prérequis et installation pas à pas (dev) |
| [02 — Configuration](docs/02-configuration.md) | Variables d'environnement, SQLite / PostgreSQL |
| [03 — Schéma de base de données](docs/03-schema-base-de-donnees.md) | Modèle relationnel, diagramme, relations |
| [04 — Rôles et droits](docs/04-roles-et-droits.md) | Rôles, permissions, matrice des droits |
| [05 — Fonctionnalités](docs/05-fonctionnalites.md) | Description fonctionnelle détaillée |
| [06 — Manuel utilisateur](docs/06-manuel-utilisateur.md) | Guide d'utilisation par rôle |
| [07 — Sauvegarde / restauration](docs/07-sauvegarde-restauration.md) | Procédures de sauvegarde et restauration |
| [08 — Déploiement](docs/08-deploiement.md) | Mise en production (Ubuntu + Gunicorn + Nginx + PostgreSQL) |
| [09 — Choix techniques](docs/09-choix-techniques.md) | Justification des choix d'architecture |
| [10 — Tests](docs/10-tests.md) | Scénarios de test et exécution |
| [11 — Limites et améliorations](docs/11-limites-et-ameliorations.md) | Limites connues et pistes futures |

---

## Stack technique

- **Backend** : Python 3 / Django 5.2
- **Base de données** : SQLite (développement) — PostgreSQL (production)
- **Frontend** : templates Django + Bootstrap 5
- **Serveur d'application** : Gunicorn derrière Nginx (production)
- **Authentification** : comptes locaux Django, gestion des rôles via groupes/permissions

---

## Démarrage rapide (développement)

Prérequis : Python 3.11+ et `git`.

```bash
# 1. Récupérer le code
git clone git@github.com:djtoters/tfe-ietcps-app.git
cd tfe-ietcps-app

# 2. Environnement virtuel + dépendances
python3 -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# 3. Configuration (copier l'exemple, adapter si besoin)
cp .env.example .env

# 4. Base de données + rôles
python manage.py migrate
python manage.py init_roles

# 5. (Optionnel) Jeu de données de démonstration aligné sur l'infrastructure
python manage.py seed_demo

# 6. Lancer le serveur de développement
python manage.py runserver
```

L'application est accessible sur http://127.0.0.1:8000/.

### Comptes de démonstration

Après `seed_demo` (mot de passe : `InfraOps-2026!`) :

| Identifiant | Rôle |
|---|---|
| `admin` | Administrateur |
| `tech` | Technicien |
| `resp` | Responsable / Superviseur |
| `lecteur` | Lecteur |

> ⚠️ Ces comptes et mots de passe sont réservés à la **démonstration**. Ils
> doivent être supprimés ou modifiés avant toute mise en production.

---

## Lancer les tests

```bash
python manage.py test
```

34 tests automatisés couvrent les scénarios du cahier des charges
(création d'utilisateur, connexion par rôle, incidents, équipements, documents,
audit, droits). Voir [docs/10-tests.md](docs/10-tests.md).

---

## Structure du projet

```text
tfe-ietcps-app/
├── config/              # Projet Django (settings, urls, wsgi/asgi)
├── apps/
│   ├── accounts/        # Utilisateurs, rôles, authentification
│   ├── inventory/       # Équipements et services
│   ├── incidents/       # Incidents, problèmes, commentaires, historique
│   ├── documents/       # Gestion documentaire + versions
│   ├── audit/           # Journal d'audit
│   └── dashboard/       # Tableau de bord
├── templates/           # Gabarits HTML (Bootstrap)
├── static/              # CSS / ressources statiques
├── docs/                # Documentation (FR)
├── manage.py
├── requirements.txt
└── .env.example
```

---

## Licence / cadre

Projet réalisé dans le cadre d'un TFE (IETCPS). Usage pédagogique.
