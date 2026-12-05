---
schema_version: 1
id: PROJECT:SPEC-5D93D4CD6E76F545
owner: PROJECT
type: specification
title: Conception du module de tests
summary: Conception du module de tests
status: archived
tags: []
relations:
- type: relates_to
  target: M002-F007
- type: relates_to
  target: M002-F008
- type: relates_to
  target: M002-F009
- type: relates_to
  target: M002-F010
- type: relates_to
  target: M002-F011
- type: relates_to
  target: M002-F012
- type: relates_to
  target: M002-F013
- type: relates_to
  target: M002-F014
- type: relates_to
  target: M002-F015
- type: relates_to
  target: M002-F016
- type: relates_to
  target: M003-F009
- type: relates_to
  target: M004-F008
- type: relates_to
  target: M005-F010
- type: relates_to
  target: M006-F007
- type: relates_to
  target: M007-F010
- type: relates_to
  target: M008-F010
legacy_source:
  path: openspec/changes/universal-testing/design.md
  sha256: b117a5ae01c480201e44d4d24460ae95f84bbd42c8d667e2e2fbbdcc40ec219c
  byte_length: 1826
  mapped_title: Conception du module de tests
---

# Conception du module de tests

## Context

[DES-109](../../../docs/design/des-109-moteur-universel-de-tests.md) est la référence d’architecture, d’état des lieux et de qualification. Le manifeste fait autorité pour les lots et dépendances.

## Goals / Non-Goals

Qualifier en M02 une interface commune hors ligne, l’isolation, la réutilisation et le parallélisme borné. Ne pas modifier M01 ni maintenir de catalogue d’adaptateurs. Ni développement ni activation dans cette proposition.

## Decisions

- Contrat indépendant du framework : déclaration d’abord, script local ensuite, adaptateur local seulement si nécessaire.
- Distinguer identité d’environnement, workspace, code, exécution et preuve : réutiliser les dépendances sans confondre deux candidats.
- Dégrader vers un périmètre plus large si l’impact ou la granularité ne peut pas être prouvé ; comparer aux suites complètes périodiques.
- Ne pas créer un second moteur d’événements. Qualification de publication et dérogations demeurent dans Release Management.

## Risks / Trade-offs

Le coût des workspaces propres est comparé aux risques de contamination. Un environnement persistant ne constitue pas un bac à sable pour du code non fiable. Le détail des protections et arbitrages figure dans DES-109.

## Migration Plan

Adoption facultative et progressive : inventorier les commandes existantes, ajouter les intégrations locales sans supprimer le chemin natif de repli, comparer leurs résultats, vérifier la conservation Copier. Aucune transformation des fichiers des enfants sans autorisation.

## Open Questions

Formats et compatibilité du protocole, deuxième framework, stockage et rétention des preuves, stratégie de snapshot et démarrage du pool. Trancher après les prototypes de qualification.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=46a080036c00ba50c602511c94dada0bcbbdc0859bcd8500938f89b31cf86aba -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M002-F007](../M002-ecosysteme-doutils-integre/F007-noyau-python-et-sdk-de-tests/M002-F007.md) |
| Associé à | [M002-F008](../M002-ecosysteme-doutils-integre/F008-contrat-et-conformite-des-integrations-locales/M002-F008.md) |
| Associé à | [M002-F009](../M002-ecosysteme-doutils-integre/F009-cli-universelle-et-qualification-locale/M002-F009.md) |
| Associé à | [M002-F010](../M002-ecosysteme-doutils-integre/F010-catalogue-et-provenance-git-des-tests/M002-F010.md) |
| Associé à | [M002-F011](../M002-ecosysteme-doutils-integre/F011-selection-et-analyse-dimpact-initiale/M002-F011.md) |
| Associé à | [M002-F012](../M002-ecosysteme-doutils-integre/F012-environnements-persistants-et-dependances-mutualisees/M002-F012.md) |
| Associé à | [M002-F013](../M002-ecosysteme-doutils-integre/F013-pool-de-workers-et-workspaces-isoles/M002-F013.md) |
| Associé à | [M002-F014](../M002-ecosysteme-doutils-integre/F014-ordonnancement-et-parallelisation-initiale/M002-F014.md) |
| Associé à | [M002-F015](../M002-ecosysteme-doutils-integre/F015-historique-preuves-et-rapports-compacts/M002-F015.md) |
| Associé à | [M002-F016](../M002-ecosysteme-doutils-integre/F016-skills-universels-de-test/M002-F016.md) |
| Associé à | [M003-F009](../M003-environnement-ia-adaptatif/F009-tests-mutualises-entre-agents-et-runtimes/M003-F009.md) |
| Associé à | [M004-F008](../M004-automatisation-intelligente-et-audits/F008-politiques-et-preuves-de-validation-des-tests/M004-F008.md) |
| Associé à | [M005-F010](../M005-industrialisation-et-maintenance/F010-industrialisation-des-environnements-de-test/M005-F010.md) |
| Associé à | [M006-F007](../M006-adoption-et-maturite-operationnelle/F007-qualification-des-tests-sur-les-projets-pilotes/M006-F007.md) |
| Associé à | [M007-F010](../M007-devblueprint-studio/F010-supervision-des-tests-dans-studio/M007-F010.md) |
| Associé à | [M008-F010](../M008-ecosysteme-ouvert/F010-interoperabilite-externe-des-services-de-test/M008-F010.md) |

<!-- blueprint:relations:end -->
