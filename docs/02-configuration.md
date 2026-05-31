# 02 — Configuration

La configuration est **pilotée par variables d'environnement** (fichier `.env`),
ce qui permet de séparer proprement développement et production et de **ne jamais
stocker de secret dans le code source** (exigence de sécurité du cahier des charges).

Le fichier `config/settings.py` lit ces variables au démarrage via
`python-dotenv`. Un modèle est fourni : `.env.example`.

## 1. Mise en place

```bash
cp .env.example .env
```

Puis éditer `.env`. Ce fichier **ne doit jamais être committé** (il est exclu par
`.gitignore`).

## 2. Variables disponibles

### Général

| Variable | Rôle | Défaut |
|---|---|---|
| `DJANGO_SECRET_KEY` | Clé secrète de signature Django | valeur de dev non sécurisée |
| `DJANGO_DEBUG` | Mode débogage (`True`/`False`) | `True` |
| `DJANGO_ALLOWED_HOSTS` | Hôtes autorisés (séparés par virgules) | `localhost,127.0.0.1` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Origines de confiance CSRF (https://…) | vide |
| `DJANGO_TIME_ZONE` | Fuseau horaire | `Europe/Brussels` |

Générer une clé secrète robuste :

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### Base de données

| Variable | Rôle | Défaut |
|---|---|---|
| `DJANGO_DB_ENGINE` | `sqlite` ou `postgres` | `sqlite` |
| `DJANGO_DB_NAME` | Nom de la base | `tfe_ietcps` |
| `DJANGO_DB_USER` | Utilisateur PostgreSQL | `tfe_ietcps` |
| `DJANGO_DB_PASSWORD` | Mot de passe PostgreSQL | vide |
| `DJANGO_DB_HOST` | Hôte de la base | `127.0.0.1` |
| `DJANGO_DB_PORT` | Port de la base | `5432` |

### Sécurité (appliquée automatiquement quand `DEBUG=False`)

| Variable | Rôle | Défaut |
|---|---|---|
| `DJANGO_SECURE_SSL_REDIRECT` | Redirection HTTP → HTTPS | `True` |
| `DJANGO_HSTS_SECONDS` | Durée HSTS | `3600` |
| `DJANGO_SESSION_COOKIE_AGE` | Durée de session (secondes) | `28800` (8 h) |

Quand `DEBUG=False`, l'application active automatiquement : cookies sécurisés
(`Secure`), `HttpOnly` sur la session, HSTS, `X-Frame-Options: DENY`,
protection du type de contenu, et la prise en compte de l'en-tête
`X-Forwarded-Proto` (reverse proxy Nginx).

### Divers

| Variable | Rôle | Défaut |
|---|---|---|
| `DJANGO_LOG_LEVEL` | Niveau de log (`INFO`, `DEBUG`, …) | `INFO` |
| `DJANGO_MAX_UPLOAD_SIZE` | Taille max des pièces jointes (octets) | `10485760` (10 Mo) |

## 3. Exemple — développement (SQLite)

```ini
DJANGO_SECRET_KEY=dev-cle-quelconque
DJANGO_DEBUG=True
DJANGO_DB_ENGINE=sqlite
```

## 4. Exemple — production (PostgreSQL)

```ini
DJANGO_SECRET_KEY=<clé robuste générée>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=infraops.tfe-ietcps.com,192.168.8.20
DJANGO_CSRF_TRUSTED_ORIGINS=https://infraops.tfe-ietcps.com
DJANGO_DB_ENGINE=postgres
DJANGO_DB_NAME=tfe_ietcps
DJANGO_DB_USER=tfe_ietcps
DJANGO_DB_PASSWORD=<mot de passe fort>
DJANGO_DB_HOST=127.0.0.1
DJANGO_DB_PORT=5432
```

## 5. Journalisation applicative

Les logs sont écrits dans `logs/application.log` (rotation automatique,
5 Mo × 5 fichiers) **et** sur la console. Le dossier `logs/` est créé
automatiquement et exclu du dépôt.

## 6. Fichiers statiques et médias

| Type | Réglage | Emplacement |
|---|---|---|
| Statiques (CSS, JS) | `STATIC_ROOT` | `staticfiles/` (généré par `collectstatic`) |
| Médias (pièces jointes, documents) | `MEDIA_ROOT` | `media/` |

En production, exécuter :

```bash
python manage.py collectstatic
```
