---
schema_version: 1
id: M001-F005:SPEC-F910BFFFC9032F26
owner: M001-F005
type: specification
title: Proposition de gestion des releases
summary: Proposition de gestion des releases
status: archived
tags: []
relations:
- type: relates_to
  target: M001-F005
legacy_source:
  path: openspec/changes/release-management/proposal.md
  sha256: b72bd162b1c4ed4fe4d7799180feb90176fe2bb1a43deccadad5059eed146beb
  byte_length: 980
  mapped_title: Proposition de gestion des releases
---

# Proposition de gestion des releases

## Why

La clôture du jalon `v0-1` demande un parcours vérifiable, réutilisable par les enfants et adapté aux versions correctives et aux préversions. Ce chantier a démarré avec le socle 0.1.2. Ses contrôles s’appliquent au candidat 1.0.0. Les archives 0.1.0 et 0.1.1 ne disposent pas de tags locaux.

## What Changes

- Étendre la CLI existante, ses contrôles Git, ses preuves REV et son template Copier.
- Introduire une source de changelog structurée, une migration simulable et des notes de publication dérivées.
- Vérifier la compatibilité des modules et associer les livraisons aux changements OpenSpec et aux jalons.

## Capabilities

### New Capabilities

- `release-management`: préparation, historique et validation des versions.

### Modified Capabilities

## Impact

CLI, Git, documentation, métadonnées, Copier, CI, modules et OpenSpec. Le jalon de clôture reste soumis à la roadmap et à l'accord humain.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=fcdf8e85313699ce2f3e1d0c0cfbea2cc3ce1ceea364d42cfe1150768182c023 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F005](../M001-F005.md) |

<!-- blueprint:relations:end -->
