# 04 — Rôles et droits

L'application met en œuvre une **gestion des droits basée sur les rôles** (RBAC)
appliquant le **principe du moindre privilège**.

## 1. Les quatre rôles

| Rôle | Code | Vocation |
|---|---|---|
| Administrateur | `ADMIN` | Gère tout : utilisateurs, configuration, données métier. |
| Technicien | `TECHNICIEN` | Crée et traite les incidents, équipements, services, documents. |
| Responsable / Superviseur | `RESPONSABLE` | Consulte les indicateurs, valide et clôture, consulte l'audit. |
| Lecteur | `LECTEUR` | Consultation seule, aucune modification. |

Le rôle est porté par le champ `User.role`. À chaque sauvegarde, un **signal**
synchronise l'utilisateur avec le **groupe Django** correspondant (créé par la
commande `init_roles`), qui porte les permissions effectives.

## 2. Matrice des droits

| Action | Lecteur | Technicien | Responsable | Admin |
|---|:--:|:--:|:--:|:--:|
| Consulter le tableau de bord | ✅ | ✅ | ✅ | ✅ |
| Consulter incidents / équipements / documents | ✅ | ✅ | ✅ | ✅ |
| Créer / modifier un incident | ❌ | ✅ | ❌ | ✅ |
| Changer le statut d'un incident | ❌ | ✅ | ✅ | ✅ |
| **Clôturer** un incident | ❌ | ❌ | ✅ | ✅ |
| Assigner un incident | ❌ | ✅ | ✅ | ✅ |
| Ajouter un commentaire / une pièce jointe | ❌ | ✅ | ✅* | ✅ |
| Créer / modifier équipement, service, document | ❌ | ✅ | ❌ | ✅ |
| Ajouter une version de document | ❌ | ✅ | ❌ | ✅ |
| **Supprimer** (incident, équipement, document…) | ❌ | ❌ | ❌ | ✅ |
| Consulter le **journal d'audit** | ❌ | ❌ | ✅ | ✅ |
| Gérer les **utilisateurs** | ❌ | ❌ | ❌ | ✅ |
| Accéder à l'admin Django (`/admin/`) | ❌ | ❌ | ❌ | ✅ |

\* Le responsable peut commenter dans le cadre de la validation
(`can_validate`). La création/modification d'objets reste réservée aux
techniciens et administrateurs (`can_edit`).

## 3. Mise en œuvre technique

Deux mécanismes complémentaires assurent le contrôle d'accès :

1. **Mixins de vue** (`apps/accounts/mixins.py`) :
   - `EditorRequiredMixin` → réservé à `can_edit` (admin, technicien) ;
   - `ValidatorRequiredMixin` → réservé à `can_validate` (admin, responsable) ;
   - `AdminRequiredMixin` → réservé aux administrateurs.
   Tout accès non autorisé renvoie une erreur **403 (Permission refusée)**.

2. **Groupes / permissions Django** générés par `init_roles`, utilisables
   également dans l'admin et pour des contrôles fins.

Propriétés d'aide disponibles sur l'utilisateur (vues et gabarits) :
`is_admin_role`, `is_technicien`, `is_responsable`, `is_lecteur`, `can_edit`,
`can_validate`.

## 4. Initialisation des rôles

```bash
python manage.py init_roles
```

Cette commande (idempotente) crée les groupes `ADMIN`, `TECHNICIEN`,
`RESPONSABLE`, `LECTEUR` et leur affecte les permissions correspondantes.

## 5. Attribuer un rôle à un utilisateur

- Via le menu **Utilisateurs** (réservé admin) : créer/modifier un compte et
  choisir son rôle.
- Ou via l'admin Django (`/admin/`).

Le changement de rôle est **journalisé** dans le journal d'audit.
