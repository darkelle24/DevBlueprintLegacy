---
schema_version: 1
id: DEC-007
type: decision
title: Reuse-first
status: implemented
summary: Évaluer les outils existants avant de développer une solution interne.
tags:
- automation
relations:
- type: relates_to
  target: DEC-005
created_on: '2026-11-30'
---

# Reuse-first

## Décision

Examiner les services existants de DevBlueprint, son catalogue et les outils
standards, puis les solutions externes. Pour un outil externe, vérifier la
licence, la provenance, le maintien, la sécurité et les cibles. Écrire un
adaptateur interne lorsqu’il faut relier l’outil au verrou, au registre ou aux
conventions du projet.

OpenSpec porte les exigences et changements. Markdownlint applique les règles
Markdown. Lychee vérifie les destinations. Le moteur documentaire résout les
identifiants, construit les relations et génère les liens.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=cffdf4f475e9bff3ca5cfbba27bddda5ad18748dafb8a984d9afb247995edc7f -->

## Tags

- [automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=a5c271b6bfd2ee0978c71f5aa6f98183d8fb2f2044b16807df9756e2e5472467 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [deterministic-automation](deterministic-automation.md) |

<!-- blueprint:relations:end -->
