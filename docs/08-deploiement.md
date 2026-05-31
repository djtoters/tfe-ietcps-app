# 08 — Déploiement (production)

Cible : **VM Ubuntu** hébergée côté maison sur le LAN `192.168.8.0/24`, avec
**Gunicorn** (serveur WSGI), **Nginx** (reverse proxy) et **PostgreSQL**.

```text
Navigateur (LAN 192.168.8.0/24)
        │  HTTP/HTTPS
        ▼
     Nginx  ──(proxy)──►  Gunicorn  ──►  Django (app)
        │                                   │
   fichiers statiques                   PostgreSQL
```

## 1. Préparation du serveur

```bash
sudo apt update && sudo apt install -y \
  python3 python3-venv python3-pip \
  postgresql nginx git
```

## 2. Base de données PostgreSQL

```bash
sudo -u postgres psql <<'SQL'
CREATE DATABASE tfe_ietcps;
CREATE USER tfe_ietcps WITH PASSWORD 'MOT_DE_PASSE_FORT';
GRANT ALL PRIVILEGES ON DATABASE tfe_ietcps TO tfe_ietcps;
ALTER DATABASE tfe_ietcps OWNER TO tfe_ietcps;
SQL
```

## 3. Déploiement du code

```bash
sudo mkdir -p /opt/tfe-ietcps-app
sudo chown $USER:$USER /opt/tfe-ietcps-app
git clone git@github.com:djtoters/tfe-ietcps-app.git /opt/tfe-ietcps-app
cd /opt/tfe-ietcps-app

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 4. Configuration `.env` (production)

```ini
DJANGO_SECRET_KEY=<clé robuste>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=192.168.8.20,infraops.tfe-ietcps.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://infraops.tfe-ietcps.com
DJANGO_DB_ENGINE=postgres
DJANGO_DB_NAME=tfe_ietcps
DJANGO_DB_USER=tfe_ietcps
DJANGO_DB_PASSWORD=MOT_DE_PASSE_FORT
DJANGO_DB_HOST=127.0.0.1
DJANGO_DB_PORT=5432
```

## 5. Initialisation

```bash
source .venv/bin/activate
python manage.py migrate
python manage.py init_roles
python manage.py collectstatic --noinput
python manage.py createsuperuser   # créer l'administrateur initial
```

> Ne **pas** exécuter `seed_demo` en production (données et comptes de démo).

## 6. Service Gunicorn (systemd)

Créer `/etc/systemd/system/tfe-ietcps.service` :

```ini
[Unit]
Description=InfraOps TFE-IETCPS (Gunicorn)
After=network.target postgresql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/tfe-ietcps-app
EnvironmentFile=/opt/tfe-ietcps-app/.env
ExecStart=/opt/tfe-ietcps-app/.venv/bin/gunicorn \
    --workers 3 \
    --bind 127.0.0.1:8001 \
    config.wsgi:application
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Activer :

```bash
sudo chown -R www-data:www-data /opt/tfe-ietcps-app
sudo systemctl daemon-reload
sudo systemctl enable --now tfe-ietcps
sudo systemctl status tfe-ietcps
```

## 7. Reverse proxy Nginx

Créer `/etc/nginx/sites-available/tfe-ietcps` :

```nginx
server {
    listen 80;
    server_name infraops.tfe-ietcps.com 192.168.8.20;

    client_max_body_size 12M;   # cohérent avec DJANGO_MAX_UPLOAD_SIZE

    location /static/ {
        alias /opt/tfe-ietcps-app/staticfiles/;
    }
    location /media/ {
        alias /opt/tfe-ietcps-app/media/;
    }
    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Activer :

```bash
sudo ln -s /etc/nginx/sites-available/tfe-ietcps /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

## 8. HTTPS (recommandé)

En interne, utiliser un certificat de l'autorité du domaine ou auto-signé. Avec
un nom public, Let's Encrypt via `certbot` est possible. Lorsque HTTPS est en
place, `DEBUG=False` active automatiquement la redirection HTTPS, HSTS et les
cookies sécurisés (cf. [02 — Configuration](02-configuration.md)).

## 9. Mise à jour de l'application

```bash
cd /opt/tfe-ietcps-app
git pull
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart tfe-ietcps
```

## 10. Vérifications post-déploiement

```bash
python manage.py check --deploy   # contrôle des réglages de sécurité
sudo systemctl status tfe-ietcps nginx postgresql
```

## 11. Réseau / pare-feu

- Ouvrir le port **80/443** depuis le LAN `192.168.8.0/24` vers la VM.
- PostgreSQL reste en écoute **locale** (`127.0.0.1`).
- Gunicorn n'est **pas** exposé directement (uniquement derrière Nginx).
