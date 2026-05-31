# 11 — Limites connues et pistes d'amélioration

## 1. Limites connues

- **Authentification locale uniquement** : les comptes sont gérés dans
  l'application (pas d'intégration LDAP/AD à ce stade).
- **Notifications** : aucune notification e-mail lors des changements
  (assignation, clôture…).
- **Versioning documentaire simple** : conservation des versions et fichiers,
  sans comparaison (diff) ni gestion de branches.
- **Recherche basique** : recherche par sous-chaîne (`icontains`), sans moteur
  d'indexation plein texte avancé.
- **Pièces jointes** : stockage sur le système de fichiers local (`media/`),
  sans antivirus ni stockage objet distant.
- **Tableau de bord** : indicateurs chiffrés et listes, sans graphiques
  interactifs.
- **Pas d'API** : l'application est consommée via son interface web.
- **Intégrations externes non développées** : imports CSV/PowerShell, alertes
  PRTG, reporting Azure (documentés comme évolutions, cf. ci-dessous).

## 2. Pistes d'amélioration (évolutions futures)

Ces fonctionnalités sont volontairement **hors périmètre** de la première
version, mais l'architecture est prête à les accueillir.

### 2.1 Intégration avec des scripts / outils externes
- **Import d'équipements depuis un fichier CSV** (alimentation de l'inventaire).
- **Alimentation via script PowerShell** (ex. inventaire AD, état des serveurs).
- **Import manuel d'alertes PRTG** et création d'incidents associés.
- **Suivi de l'état des sauvegardes** (ingestion de rapports).
- **Récupération / encodage de recommandations Azure** (Advisor, Monitor).

> Ces intégrations pourraient être exposées via des **commandes de gestion**
> Django (`manage.py import_xxx`) ou une **API REST** dédiée.

### 2.2 Authentification d'entreprise
- Intégration **LDAP / Active Directory** (`django-auth-ldap`) pour
  l'authentification contre le domaine `tfe-ietcps.com`, avec mapping
  groupes AD → rôles.

### 2.3 Notifications
- **Notifications e-mail** (assignation, escalade d'incident critique, clôture).
- Éventuellement notifications temps réel (websockets).

### 2.4 API REST
- Exposition d'une **API REST** (Django REST Framework) pour l'intégration avec
  d'autres outils et l'automatisation.

### 2.5 Recherche et base de connaissances
- **Moteur de recherche avancé** (PostgreSQL full-text ou OpenSearch).
- **Base de connaissances** interrogeable à partir des incidents/solutions.
- **RAG sur la documentation technique** (recherche augmentée par IA).

### 2.6 Reporting et supervision
- **Graphiques** et tableaux de bord enrichis (tendances, délais de résolution).
- **Export** PDF/Excel des rapports d'exploitation.
- **Reporting Azure** (coûts, sécurité, disponibilité, gouvernance).

### 2.7 Versioning documentaire avancé
- Comparaison de versions, validation/approbation de documents, cycle de vie
  documentaire.

## 3. Priorisation suggérée

| Priorité | Évolution | Bénéfice |
|---|---|---|
| 1 | Authentification LDAP/AD | Cohérence avec l'infrastructure, SSO |
| 2 | Notifications e-mail | Réactivité sur les incidents critiques |
| 3 | Import CSV / PowerShell | Alimentation rapide de l'inventaire |
| 4 | API REST | Ouverture aux automatisations |
| 5 | Reporting / graphiques | Pilotage et restitution |

Ces évolutions ne doivent pas mettre en danger le périmètre principal, qui reste
**fonctionnel, documenté et démontrable**.
