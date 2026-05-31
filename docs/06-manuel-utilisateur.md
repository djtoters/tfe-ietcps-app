# 06 — Manuel utilisateur

Ce manuel guide l'utilisation quotidienne de l'application.

## 1. Se connecter

1. Ouvrir l'application (ex. http://127.0.0.1:8000/ en développement).
2. Saisir son identifiant et son mot de passe.
3. Après connexion, le **tableau de bord** s'affiche.

Pour se déconnecter : bouton **Déconnexion** en haut à droite.

## 2. Navigation

Le menu latéral gauche donne accès aux sections selon le rôle :

- **Tableau de bord** — vue d'ensemble.
- **Incidents** — liste et gestion des incidents (badge = incidents ouverts).
- **Problèmes** — problèmes récurrents.
- **Équipements** / **Services** — inventaire.
- **Documentation** — documents techniques.
- **Journal d'audit** — (responsable / admin).
- **Utilisateurs** / **Administration** — (admin).

## 3. Créer un incident (technicien / admin)

1. Menu **Incidents** → bouton **Nouvel incident** (ou depuis le tableau de bord).
2. Renseigner : titre, description, catégorie, priorité.
3. Optionnel : équipement, service, problème rattaché, technicien assigné.
4. **Enregistrer**. L'incident est créé au statut *Nouveau* et une entrée
   d'historique + d'audit est générée.

## 4. Traiter un incident

Sur la page de détail d'un incident :

- **Changer le statut** : choisir le nouveau statut ; si *Résolu* / *Clôturé*,
  renseigner la **solution appliquée**. La date de résolution/clôture est
  remplie automatiquement.
  *(La clôture nécessite un rôle responsable ou administrateur.)*
- **Assigner** : sélectionner un technicien dans l'encadré *Assignation*.
- **Commenter** : ajouter une note de suivi.
- **Joindre un fichier** : capture, log, document.
- **Historique** : visible dans la colonne de droite (statut, priorité,
  assignation, avec auteur et date).

## 5. Rechercher et filtrer

- **Incidents** : barre de recherche (titre/description) + filtres statut,
  priorité, catégorie, et case « Mes incidents ».
- **Équipements** : recherche (nom, IP, rôle, OS) + filtre par site.
- **Documents** : recherche (titre, description, mots-clés) + filtre catégorie.

## 6. Gérer l'inventaire (technicien / admin)

- **Équipements** → *Nouvel équipement* : renseigner nom, type, site, IP, VLAN,
  rôle, OS, criticité, statut, services hébergés, remarques.
- **Services** → *Nouveau service* : nom, type, site, criticité, statut.

La page de détail d'un équipement liste ses **services** et ses **incidents**.

## 7. Documentation technique

- **Documentation** → *Nouveau document* : titre, description, catégorie,
  mots-clés, et liens optionnels (équipement / incident).
- Sur la page du document : **Ajouter une version** (numéro de version, fichier,
  notes). L'historique des versions est conservé.

## 8. Tableau de bord

Le tableau de bord se met à jour automatiquement et met en évidence :

- les incidents **critiques** et **non assignés** (à traiter en priorité) ;
- la répartition par statut et catégorie ;
- les équipements critiques et l'activité récente.

## 9. Consulter le journal d'audit (responsable / admin)

Menu **Journal d'audit** : liste horodatée des actions, avec filtres par
**action** et par **utilisateur**.

## 10. Gérer les utilisateurs (admin)

Menu **Utilisateurs** :

- **Nouvel utilisateur** : identifiant, nom, e-mail, **rôle**, fonction, téléphone.
- Modifier un compte, (dés)activer, ou **réinitialiser le mot de passe**.

## 11. Profil personnel

Icône ⚙️ en haut à droite → page de profil : informations et incidents assignés,
bouton de **changement de mot de passe**.
