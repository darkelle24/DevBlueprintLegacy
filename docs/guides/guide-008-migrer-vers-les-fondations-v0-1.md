---
schema_version: 1
id: GUIDE-008
type: guide
title: Migrer vers les fondations V0.1
status: implemented
summary: Vérifier le plan Copier, les outils verrouillés et les personnalisations.
tags:
- automation
relations:
- type: relates_to
  target: DEC-002
- type: relates_to
  target: DEC-007
created_on: '2026-11-30'
---

# Migrer vers les fondations V0.1

Ce guide décrit l’adoption historique des fondations V0.1. Pour passer
du socle 0.1.2 à 1.0.0, suivez la
[procédure de transition du guide de bootstrap](bootstrap.md#transition-du-socle-012-vers-100).

## Préparation

Construire la roue candidate avec le [guide de bootstrap](bootstrap.md).
Depuis un checkout propre, exécuter `blueprint update --plan` avec
la provenance Copier approuvée. Le plan indique les nouvelles entrées
obligatoires. Les versions des entrées déjà verrouillées restent celles
du projet. Un conflit sur un fichier partagé doit être revu avant
`--preserve`. Tester d’abord dans un enfant jetable.

Appliquer le plan approuvé, puis `blueprint setup --plan` et
`blueprint setup`. Une désactivation historique de Markdownlint doit
être corrigée explicitement dans `project.yml` pour une cible applicable.
Utiliser `blueprint vscode agents --plan` et `blueprint vscode agents`
pour ajouter les tâches si le fichier partagé a été préservé.

`setup` conserve les fichiers OpenSpec existants et refuse d’écraser
une Skill modifiée. Après revue, comparer les fichiers générés par
OpenSpec et reporter les personnalisations dans une Skill distincte.
Vérifier `blueprint doctor`, `blueprint validate` et les différences Git.

Les installations natives partagées fonctionnent sur Linux x64 et arm64
et Windows x64. Markdownlint dispose aussi de sa recette de module Docker.
Pour valider un projet ciblant Docker, exécuter les outils depuis l’hôte ou
depuis un environnement de développement Linux avec Python et Node.js
compatibles. Les images de production n’installent aucun de ces validateurs.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=cffdf4f475e9bff3ca5cfbba27bddda5ad18748dafb8a984d9afb247995edc7f -->

## Tags

- [automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=0fbe59a1d32cda47a9c19827afaae7f2a3265d0920dd2953a715915dc96a18ec -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [self-hosting — decisions](../decisions/self-hosting.md) |
| Associé à | [DEC-007-reuse-first](../decisions/DEC-007-reuse-first.md) |

<!-- blueprint:relations:end -->
