---
schema_version: 1
id: PROJECT:SPEC-11BF5C03966F15C0
owner: PROJECT
type: specification
title: 'Proposition : moteur universel de tests'
summary: 'Proposition : moteur universel de tests'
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
  path: openspec/changes/universal-testing/proposal.md
  sha256: 00be5c814011050575f4700f5cfff84c91100bcea6c2773d29bfdfb87b51f1ba
  byte_length: 1309
  mapped_title: 'Proposition : moteur universel de tests'
---

# Proposition : moteur universel de tests

## Why

DevBlueprint ne dispose pas d’une interface commune pour choisir les tests, réutiliser les environnements compatibles et rattacher les résultats au code réellement testé. Les projets enfants ne doivent pas dépendre du framework utilisé par DevBlueprint.

## What Changes

- Planifier le module facultatif `testing`, son SDK, le contrat d’intégration locale et les preuves d’exécution.
- Qualifier dès M02 la réutilisation des environnements, les workspaces isolés et la parallélisation, puis étendre l’exploitation dans M03 à M08.
- Laisser M01 intact. Ce changement ne publie rien et ne crée ni moteur, ni catalogue d’adaptateurs distribués.

## Capabilities

### New Capabilities

- `universal-testing`: découverte, sélection, exécution isolée et preuves normalisées pour plusieurs frameworks.

### Modified Capabilities

Aucune dans cette proposition ; l’intégration des politiques d’événements et de release est planifiée en M04.

## Impact

La feuille de route et [DES-109](../../../docs/design/des-109-moteur-universel-de-tests.md) décrivent les futures interfaces CLI, SDK, CI et Studio. Les intégrations concrètes restent la propriété des projets. Aucun changement de comportement des commandes actuelles.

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
