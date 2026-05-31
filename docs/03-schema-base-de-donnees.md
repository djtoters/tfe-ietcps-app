# 03 — Schéma de la base de données

L'application repose sur une base de données relationnelle. Ce document décrit
les tables (modèles Django), leurs champs principaux et leurs relations.

## 1. Vue d'ensemble (diagramme)

```mermaid
erDiagram
    USER ||--o{ INCIDENT : "crée / est assigné"
    USER ||--o{ INCIDENT_COMMENT : écrit
    USER ||--o{ INCIDENT_HISTORY : "réalise"
    USER ||--o{ DOCUMENT : crée
    USER ||--o{ AUDIT_LOG : génère
    USER ||--o{ PROBLEM : crée

    INCIDENT_CATEGORY ||--o{ INCIDENT : classe
    PROBLEM ||--o{ INCIDENT : regroupe
    EQUIPMENT ||--o{ INCIDENT : concerné
    SERVICE ||--o{ INCIDENT : concerné

    INCIDENT ||--o{ INCIDENT_COMMENT : possède
    INCIDENT ||--o{ INCIDENT_HISTORY : possède
    INCIDENT ||--o{ INCIDENT_ATTACHMENT : possède

    EQUIPMENT }o--o{ SERVICE : héberge
    EQUIPMENT ||--o{ DOCUMENT : "documenté par"
    INCIDENT ||--o{ DOCUMENT : "documenté par"

    DOCUMENT_CATEGORY ||--o{ DOCUMENT : classe
    DOCUMENT ||--o{ DOCUMENT_VERSION : versionné

    USER {
        int id PK
        string username
        string role
        string email
        string job_title
        bool is_active
    }
    INCIDENT {
        int id PK
        string title
        text description
        string priority
        string status
        datetime created_at
        datetime resolved_at
        datetime closed_at
        text resolution
    }
    PROBLEM {
        int id PK
        string title
        string status
        text probable_cause
        text workaround
        text permanent_solution
    }
    EQUIPMENT {
        int id PK
        string name
        string equipment_type
        string site
        string ip_address
        string criticality
        string status
    }
    SERVICE {
        int id PK
        string name
        string service_type
        string criticality
        string status
    }
    DOCUMENT {
        int id PK
        string title
        string tags
        datetime updated_at
    }
    DOCUMENT_VERSION {
        int id PK
        string version_label
        file file
        datetime uploaded_at
    }
    AUDIT_LOG {
        int id PK
        datetime timestamp
        string action
        string target_type
        string target_repr
        string ip_address
    }
```

## 2. Tables (modèles)

### `accounts.User` — utilisateurs
Étend le modèle utilisateur Django.

| Champ | Type | Remarque |
|---|---|---|
| `username`, `password`, `email`, `first_name`, `last_name` | hérités | mot de passe haché (PBKDF2) |
| `role` | choix | `ADMIN`, `TECHNICIEN`, `RESPONSABLE`, `LECTEUR` |
| `job_title` | texte | fonction |
| `phone` | texte | téléphone |
| `is_active`, `is_staff`, `is_superuser` | booléens | hérités |

### `inventory.Service` — services
| Champ | Type |
|---|---|
| `name` | texte (unique) |
| `service_type` | choix (DNS, DHCP, AD, VPN, BACKUP, MONITORING, FILE, WEB, AZURE, OTHER) |
| `site` | choix (HOME, AZURE, VPN, OTHER) |
| `description` | texte |
| `criticality` | choix (LOW, MEDIUM, HIGH, CRITICAL) |
| `status` | choix (ACTIVE, MAINTENANCE, DEGRADED, DECOMMISSIONED, PLANNED) |

### `inventory.Equipment` — équipements
| Champ | Type |
|---|---|
| `name` | texte (unique) |
| `equipment_type` | choix (DC, FILE_SERVER, WEB_SERVER, VM, FIREWALL, SWITCH, ROUTER, AZURE_RESOURCE, BACKUP, MONITORING, OTHER) |
| `site` | choix (HOME, AZURE, VPN, OTHER) |
| `ip_address` | adresse IP |
| `vlan`, `role`, `operating_system`, `location` | texte |
| `criticality`, `status` | choix |
| `services` | **M2M** vers `Service` |
| `notes` | texte |
| `date_added`, `updated_at` | dates |

### `incidents.IncidentCategory` — catégories d'incident
`name`, `slug`, `description` — ex. Réseau, Serveur, Sauvegarde, Sécurité, Azure, Active Directory, VPN.

### `incidents.Problem` — problèmes récurrents (ITIL)
| Champ | Type |
|---|---|
| `title`, `description` | texte |
| `probable_cause` | texte (cause probable) |
| `workaround` | texte (solution temporaire) |
| `permanent_solution` | texte (solution définitive) |
| `status` | choix (OPEN, INVESTIGATING, WORKAROUND, RESOLVED, CLOSED) |
| `created_by` | FK → User |

### `incidents.Incident` — incidents
| Champ | Type | Relation |
|---|---|---|
| `title`, `description` | texte | |
| `category` | FK → `IncidentCategory` | PROTECT |
| `priority` | choix (LOW, MEDIUM, HIGH, CRITICAL) | |
| `status` | choix (NEW, IN_PROGRESS, ON_HOLD, RESOLVED, CLOSED) | indexé |
| `equipment` | FK → `Equipment` | nullable |
| `service` | FK → `Service` | nullable |
| `problem` | FK → `Problem` | nullable |
| `assigned_to` | FK → `User` | nullable |
| `created_by` | FK → `User` | |
| `resolution` | texte | solution appliquée |
| `created_at`, `updated_at`, `resolved_at`, `closed_at` | dates | |

Permissions personnalisées : `assign_incident`, `close_incident`.

### `incidents.IncidentComment` — commentaires / notes de suivi
`incident` (FK), `author` (FK User), `body`, `created_at`.

### `incidents.IncidentHistory` — historique des changements
`incident` (FK), `user` (FK), `field`, `old_value`, `new_value`, `timestamp`.

### `incidents.IncidentAttachment` — pièces jointes
`incident` (FK), `file`, `label`, `uploaded_by` (FK), `uploaded_at`.

### `documents.DocumentCategory` — catégories de document
`name`, `slug`, `description` — ex. Réseau, Active Directory, Sécurité, Sauvegarde, Azure, Supervision, Procédures, Schémas.

### `documents.Document` — documents techniques
| Champ | Type | Relation |
|---|---|---|
| `title`, `description`, `tags` | texte | |
| `category` | FK → `DocumentCategory` | PROTECT |
| `related_equipment` | FK → `Equipment` | nullable |
| `related_incident` | FK → `Incident` | nullable |
| `created_by` | FK → `User` | |
| `created_at`, `updated_at` | dates | |

### `documents.DocumentVersion` — versions de document
`document` (FK), `version_label`, `file`, `notes`, `uploaded_by` (FK), `uploaded_at`.

### `audit.AuditLog` — journal d'audit
| Champ | Type |
|---|---|
| `timestamp` | date (indexé) |
| `user` | FK → User (nullable, SET_NULL) |
| `action` | choix (CREATE, UPDATE, DELETE, STATUS_CHANGE, PRIORITY_CHANGE, ASSIGN, LOGIN, LOGOUT, LOGIN_FAILED) |
| `target_type`, `target_id`, `target_repr` | texte |
| `description` | texte |
| `ip_address` | adresse IP |

## 3. Principales relations métier

- Un **incident** est rattaché à **une catégorie** et peut être lié à **un
  équipement** et/ou **un service**.
- Un **incident** peut être **assigné** à un utilisateur (technicien/admin).
- Plusieurs **incidents** peuvent être reliés à un même **problème** (cause racine).
- Un **équipement** héberge plusieurs **services** (relation N–N) et inversement.
- Un **document** est classé dans **une catégorie** et peut être lié à **un
  équipement** ou **un incident** ; il possède une ou plusieurs **versions**.
- Chaque changement important génère une entrée d'**historique** (incidents) et
  une entrée du **journal d'audit** (toutes les actions sensibles).

## 4. Intégrité référentielle

- `category` des incidents/documents : `PROTECT` (empêche la suppression d'une
  catégorie encore utilisée).
- Liens optionnels (`equipment`, `service`, `assigned_to`, `created_by`) :
  `SET_NULL` pour préserver l'historique même si l'objet lié est supprimé.
- Commentaires, historique, versions, pièces jointes : `CASCADE` (supprimés avec
  leur parent).
