# 07 — Sauvegarde et restauration

Ce document décrit la sauvegarde et la restauration de l'application : base de
données et fichiers médias (documents, pièces jointes).

## 1. Éléments à sauvegarder

| Élément | Emplacement | Importance |
|---|---|---|
| Base de données | PostgreSQL (prod) ou `db.sqlite3` (dev) | **Critique** |
| Fichiers médias | dossier `media/` | **Critique** |
| Configuration | fichier `.env` | Important (secrets) |
| Code source | dépôt Git | Versionné |

> Le code étant versionné dans Git, la sauvegarde porte surtout sur les
> **données** (base + médias) et la **configuration**.

## 2. Sauvegarde — PostgreSQL (production)

### Base de données

```bash
# Dump compressé horodaté
pg_dump -U tfe_ietcps -h 127.0.0.1 tfe_ietcps \
  | gzip > backup_tfe_$(date +%F_%H%M).sql.gz
```

### Fichiers médias

```bash
tar czf media_$(date +%F_%H%M).tar.gz media/
```

### Automatisation (cron, exemple quotidien à 2 h)

```cron
0 2 * * * cd /opt/tfe-ietcps-app && pg_dump -U tfe_ietcps tfe_ietcps | gzip > /var/backups/tfe/db_$(date +\%F).sql.gz
15 2 * * * cd /opt/tfe-ietcps-app && tar czf /var/backups/tfe/media_$(date +\%F).tar.gz media/
```

## 3. Restauration — PostgreSQL

```bash
# 1. (Re)créer la base si nécessaire
createdb -U postgres tfe_ietcps

# 2. Restaurer le dump
gunzip -c backup_tfe_2026-05-31_0200.sql.gz | psql -U tfe_ietcps -h 127.0.0.1 tfe_ietcps

# 3. Restaurer les médias
tar xzf media_2026-05-31_0200.tar.gz

# 4. Appliquer d'éventuelles migrations
python manage.py migrate
```

## 4. Sauvegarde / restauration — SQLite (développement)

```bash
# Sauvegarde : copier le fichier (application arrêtée de préférence)
cp db.sqlite3 db_backup_$(date +%F).sqlite3
cp -r media/ media_backup/

# Restauration
cp db_backup_2026-05-31.sqlite3 db.sqlite3
```

## 5. Export / import indépendant du moteur (dumpdata)

Django permet un export logique (JSON), utile pour migrer SQLite → PostgreSQL :

```bash
# Export (hors tables techniques)
python manage.py dumpdata --natural-foreign --natural-primary \
  --exclude contenttypes --exclude auth.permission \
  --indent 2 > sauvegarde_donnees.json

# Import sur une base vide migrée
python manage.py loaddata sauvegarde_donnees.json
```

## 6. Bonnes pratiques

- Stocker les sauvegardes **hors de la machine** (autre hôte, autre site).
- **Tester régulièrement** la restauration sur un environnement de test.
- Conserver une **rétention** (ex. 7 quotidiennes + 4 hebdomadaires).
- Protéger les sauvegardes (droits d'accès, chiffrement si nécessaire) : elles
  contiennent des données d'exploitation.
- Sauvegarder le fichier `.env` séparément et de façon sécurisée (il contient des
  secrets).
