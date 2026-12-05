---
schema_version: 1
id: M001-F006:SPEC-8D1C6CEE5603B9B3
owner: M001-F006
type: specification
title: Conception
summary: Conception
status: archived
tags: []
relations:
- type: relates_to
  target: M001-F006
legacy_source:
  path: openspec/changes/roadmap-generations/design.md
  sha256: f575e4da8840d0cd1cfb254fb1e05a6d630d9f4ab47f786b02fed849b204aeec
  byte_length: 1722
  mapped_title: Conception
---

# Conception

## Context

Le projet distingue déjà les tâches OpenSpec et les preuves Git. Le registre
de releases possède des cibles et un contrôle du candidat.

## Goals / Non-Goals

La roadmap conserve les décisions de planification. OpenSpec conserve les
exigences et les tâches. Le registre conserve les publications attestées.
Les chantiers futurs restent au stade de planification.

## Decisions

- Un manifeste YAML optionnel appartient au projet. Les prochaines fonctionnalités
  gardent leur identifiant sans numéro mineur ou patch. Pour une livraison
  qualifiée, le registre associe le numéro, les fonctionnalités et le rapport
  d’audit du candidat. Le verrou de projet couvre le calcul et l’écriture.
- Pour une migration obligatoire, le registre associe une procédure, un fichier
  versionné de résultats, les vérifications et les risques résiduels.
- Le nom canonique d'un changement survit à son déplacement sous l'archive
  officielle. Les collisions sont signalées.
- Les évolutions majeures orientées produit requièrent une justification,
  des effets propres à la release, un bilan de génération et des preuves
  indépendantes.
- La distribution inclut un exemple générique. L'adoption d'une roadmap
  locale passe par la simulation Copier et conserve les fichiers du projet.

## Risks / Trade-offs

- Des références actives et archivées homonymes demandent un arbitrage.
- Un statut de planification dépend des preuves de son auteur. La publication
  reste calculée à partir du registre et de Git.
- Les contrôles mécaniques vérifient les références et les déclarations.
  La qualification des ruptures et la valeur d'une génération restent humaines.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=070606756d124c6be2674ebd5ad6e1e07fd4839fdd006fd6b0b45635ca36ac2e -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F006](../M001-F006.md) |

<!-- blueprint:relations:end -->
