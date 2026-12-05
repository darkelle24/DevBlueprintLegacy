---
schema_version: 1
id: M001-F006:SPEC-1B0140C243F3739A
owner: M001-F006
type: specification
title: Roadmap par générations
summary: Roadmap par générations
status: archived
tags: []
relations:
- type: relates_to
  target: M001-F006
legacy_source:
  path: openspec/changes/roadmap-generations/proposal.md
  sha256: 3d1a566babcf9ad7d904413d652b9903f7267dbff255ef5310fa89c990bd1509
  byte_length: 1198
  mapped_title: Roadmap par générations
---

# Roadmap par générations

## Why

Les cycles historiques agrègent des évolutions trop larges. Les projets ont
besoin de cibles révisables, de preuves de livraison et d'une politique
de versionnement qui tient compte de leurs engagements publics.

## What Changes

- Décrire les générations, fonctionnalités et dépendances par identifiants stables.
- Relier la roadmap aux changements OpenSpec actifs ou archivés.
- Ajouter des lectures et des validations déterministes à la CLI.
- Distribuer le standard générique et conserver les feuilles de route locales.
- Qualifier les versions produit, les audits et les migrations dans le registre.
- Attribuer les mineures et patchs aux lots qualifiés après accord humain.
- Vérifier les procédures, références et preuves de migrations obligatoires.

## Capabilities

### New Capabilities

- `roadmap-planning`: contrat de planification et opérations de consultation.

### Modified Capabilities

- `git-standard`: classification des releases et traçabilité de la compatibilité.

## Impact

CLI, contrats, changelog, workflows, documentation et template Copier. Les
versions, tags et preuves historiques gardent leurs références.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=070606756d124c6be2674ebd5ad6e1e07fd4839fdd006fd6b0b45635ca36ac2e -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F006](../M001-F006.md) |

<!-- blueprint:relations:end -->
