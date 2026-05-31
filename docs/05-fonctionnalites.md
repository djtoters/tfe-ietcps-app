# 05 — Fonctionnalités

Description fonctionnelle de l'application.

## 1. Authentification et comptes

- Connexion par identifiant / mot de passe (comptes locaux Django).
- Mots de passe **hachés** (PBKDF2) et soumis à des règles de robustesse
  (longueur minimale 10, refus des mots de passe courants/numériques/similaires).
- Page de profil : informations personnelles et incidents assignés.
- Changement de mot de passe (par l'utilisateur, ou par l'admin pour un compte).
- Gestion des utilisateurs et des rôles (réservée aux administrateurs).

## 2. Gestion des incidents

Cœur métier de l'application. Cycle de vie :

```text
NOUVEAU → EN COURS → EN ATTENTE → RÉSOLU → CLÔTURÉ
```

Chaque incident comporte :

- titre, description, date de création ;
- **catégorie** (réseau, serveur, sauvegarde, sécurité, Azure, AD, VPN…) ;
- **priorité** (faible, moyen, élevé, critique) ;
- **statut** (nouveau, en cours, en attente, résolu, clôturé) ;
- **équipement** et/ou **service** concerné ;
- **technicien assigné** ;
- **commentaires** / notes de suivi ;
- **historique** des changements (statut, priorité, assignation…) ;
- **pièces jointes** ;
- date de résolution / de clôture ;
- **solution appliquée** à la clôture.

Fonctions associées : recherche plein texte, filtres (statut, priorité,
catégorie, « mes incidents »), changement de statut, assignation, ajout de
commentaires et de pièces jointes.

> Règle métier : la **clôture** est réservée aux profils valideurs
> (responsable / administrateur).

## 3. Gestion des problèmes récurrents (ITIL)

Permet de modéliser les **causes racines** reliant plusieurs incidents :

- titre, description ;
- cause probable ;
- solution de contournement (temporaire) ;
- solution définitive ;
- statut (ouvert, en investigation, contournement, résolu, clôturé) ;
- liste des incidents rattachés.

## 4. Gestion des équipements et services

Référence les éléments de l'infrastructure :

- **Équipements** : contrôleurs de domaine, serveurs, VM, firewalls, switches,
  routeurs/passerelles, ressources Azure, systèmes de sauvegarde/supervision.
  Champs : nom, type, site (Maison/Azure/VPN), IP, VLAN, rôle, OS, localisation,
  criticité, statut, services hébergés, remarques.
- **Services** : DNS, DHCP, AD, VPN, sauvegarde, supervision, etc., avec type,
  site, criticité, statut.

Les incidents et les documents peuvent être **rattachés** à un équipement ou un
service, ce qui relie directement l'application à l'infrastructure.

## 5. Gestion documentaire

Centralise la documentation technique pour permettre la reprise du SI :

- classement par **catégorie** (réseau, AD, sécurité, sauvegarde, Azure,
  supervision, procédures, schémas) ;
- titre, description, mots-clés (recherche) ;
- **versions** successives avec fichier joint et notes de version ;
- liaison possible à un équipement ou à un incident ;
- recherche par titre, description ou mots-clés.

> Le volet **Azure** (Advisor, Monitor, Log Analytics, coûts, gouvernance) est
> intégré sous forme de **documents** dans cette section (cf. cahier des charges).

## 6. Tableau de bord

Vue synthétique de l'exploitation :

- nombre d'incidents ouverts, critiques, non assignés, résolus ;
- répartition des incidents par **statut** et par **catégorie** ;
- inventaire (nombre d'équipements, de services, problèmes ouverts) ;
- équipements **critiques** ;
- derniers incidents et derniers documents ;
- **éléments nécessitant une action** (incidents non assignés, par priorité).

## 7. Journalisation et traçabilité

Toute action sensible est enregistrée dans un **journal d'audit** consultable
(admin / responsable) : création, modification, changement de statut/priorité,
assignation, suppression, connexions et échecs de connexion. Chaque entrée
conserve l'horodatage, l'utilisateur, l'action, l'objet concerné, un détail et
l'adresse IP.

## 8. Administration

Interface d'administration Django (`/admin/`) réservée aux administrateurs pour
la gestion avancée des données et des catégories.
