---
schema_version: 1
id: M001-F005:SPEC-87D72C68E35C12C0
owner: M001-F005
type: specification
title: Conception de la gestion des releases
summary: Conception de la gestion des releases
status: archived
tags: []
relations:
- type: relates_to
  target: M001-F005
legacy_source:
  path: openspec/changes/release-management/design.md
  sha256: 8409ea736ae5a1b0e220d275db161bcc079a0a7b2a092e70729ef6730a2ee20e
  byte_length: 1907
  mapped_title: Conception de la gestion des releases
---

# Conception de la gestion des releases

## Context

DEC-002 et DEC-003 définissent la propriété du socle, le premier parent Git et les rapports REV. Le catalogue et les verrous distinguent déjà les versions du module et du logiciel tiers.

## Goals / Non-Goals

**Goals:** préserver l'historique, produire des sorties ciblées, simuler les opérations et contrôler les composants sans IA.

**Non-Goals:** modifier les jalons approuvés, installer une infrastructure de publication ou publier une version pendant ce chantier.

## Decisions

- Réutiliser les commandes DevBlueprint et la qualification Gitmoji. La chaîne de premier parent demeure l'unité d'intégration. Les commits de branche enrichissent le détail du merge.
- Déléguer SemVer à `semantic-version` verrouillé. `packaging.version` suit PEP 440, qui n'offre pas le même ordre ni les mêmes identifiants. Commitizen et semantic-release privilégient l'inférence depuis les commits, tandis que git-cliff ne vérifie pas les relations REV, OpenSpec ou Copier. Le rendu et les preuves restent donc dans la CLI existante.
- Utiliser une source YAML projet dérivée sans perte du journal existant, avec métadonnées typées et blocs éditoriaux conservés. Un tag attesté et une archive éditoriale ont des statuts distincts.
- Garder la cible OpenSpec dans le projet, hors des fichiers internes OpenSpec. La validation officielle reste dans le chemin de validation existant. Un état de tâche achevé reste distinct d'une intégration publiée.
- Garder les validations de release en lecture seule. La création du commit, du tag, le push et la publication sont des actes distincts.

## Risks / Trade-offs

Le temps et la provenance des archives anciennes peuvent rester inconnus. Les migrations sur les enfants réutilisent la propriété Copier et restent explicites. L'audit indépendant doit porter sur le candidat exact.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=fcdf8e85313699ce2f3e1d0c0cfbea2cc3ce1ceea364d42cfe1150768182c023 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F005](../M001-F005.md) |

<!-- blueprint:relations:end -->
