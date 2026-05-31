# 01 — Installation (environnement de développement)

Ce document décrit l'installation de l'application sur un poste de développement.
Pour la mise en production, voir [08 — Déploiement](08-deploiement.md).

## 1. Prérequis

| Élément | Version recommandée |
|---|---|
| Python | 3.11 ou supérieur |
| pip | fourni avec Python |
| git | 2.x |
| Système | Linux, macOS ou Windows |

Vérifier Python :

```bash
python3 --version
```

## 2. Récupération du code

```bash
git clone git@github.com:djtoters/tfe-ietcps-app.git
cd tfe-ietcps-app
```

## 3. Environnement virtuel Python

L'environnement virtuel isole les dépendances du projet du reste du système.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows PowerShell
```

Une fois activé, l'invite affiche `(.venv)`.

## 4. Installation des dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Dépendances principales (cf. `requirements.txt`) :

- **Django** — framework web
- **psycopg** — pilote PostgreSQL (production)
- **gunicorn** — serveur WSGI (production)
- **whitenoise** — service des fichiers statiques
- **python-dotenv** — lecture du fichier `.env`
- **Pillow** — gestion des images / pièces jointes

## 5. Configuration

Copier le modèle de configuration :

```bash
cp .env.example .env
```

En développement, les valeurs par défaut conviennent (SQLite, `DEBUG=True`).
Voir [02 — Configuration](02-configuration.md) pour le détail des variables.

## 6. Initialisation de la base de données

```bash
python manage.py migrate        # crée les tables
python manage.py init_roles     # crée les groupes de rôles et leurs permissions
```

## 7. (Optionnel) Données de démonstration

Pour disposer immédiatement d'un jeu de données réaliste aligné sur
l'infrastructure (équipements DC-01, OPNsense, VM WireGuard, DC Azure, incidents,
documents, comptes de test) :

```bash
python manage.py seed_demo
```

Pour repartir d'une base propre (purge des données métier puis rechargement) :

```bash
python manage.py seed_demo --reset
```

## 8. Création d'un compte administrateur (sans données de démo)

Si vous n'utilisez pas `seed_demo`, créez un super-utilisateur :

```bash
python manage.py createsuperuser
```

Pensez ensuite à lui attribuer le rôle **Administrateur** dans l'interface
d'administration (`/admin/`) ou via le menu *Utilisateurs*.

## 9. Lancement du serveur de développement

```bash
python manage.py runserver
```

Accès : http://127.0.0.1:8000/

Pour exposer l'application sur le réseau local (port 8000) :

```bash
python manage.py runserver 0.0.0.0:8000
```

## 10. Vérification

- La page de connexion s'affiche sur `/comptes/connexion/`.
- Après connexion, le tableau de bord est accessible.
- Lancer les tests pour valider l'installation :

```bash
python manage.py test
```

Résultat attendu : `OK` (34 tests).
