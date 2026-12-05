---
schema_version: 1
id: PROJECT:SPEC-55F2FE4DE2F8062B
owner: PROJECT
type: specification
title: Universal testing
summary: Universal testing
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
  path: openspec/changes/universal-testing/specs/universal-testing/spec.md
  sha256: 61b5e70304d01170ed2f56db791d6b92182d40aecea55d08527d2b0c75475c2c
  byte_length: 3368
  mapped_title: Universal testing
---

# Universal testing

## ADDED Requirements

### Requirement: Integrate project-owned test frameworks

The optional testing module SHALL expose a versioned integration contract and a conformance suite. Its SDK SHALL work without an AI model or remote service and SHALL NOT ship a framework adapter catalog.

#### Scenario: An unknown framework joins a mixed-language project

- **WHEN** a project provides a conformant declaration, local script or local adapter
- **THEN** it can discover and execute tests alongside another framework without changing the engine
- **AND** the report distinguishes requested selection, actual execution and unsupported capabilities
- **AND** a template update preserves the project integration and tests

### Requirement: Select affected tests conservatively

The engine SHALL associate tests with stable project identities and derive Git and publication metadata where available. It SHALL explain and reproduce selections from the exact code, catalog and policy inputs.

#### Scenario: An old test can be affected by a local change

- **WHEN** an uncommitted change affects its component, or impact inputs are incomplete or stale
- **THEN** the engine selects the affected regression tests or widens the scope with a reason
- **AND** it never reports an empty required selection as successful

#### Scenario: Release qualification chooses a scope

- **WHEN** a candidate is qualified as a minor or major release
- **THEN** the minor scope includes impacted, changed and required tests since the relevant publication, or widens without a reliable baseline
- **AND** the major scope executes every applicable test and identifies non-executed or incompatible tests

### Requirement: Reuse environments without sharing mutable execution state

The engine SHALL verify environment compatibility independently of the source snapshot, reserve isolated workspaces and coordinate test-framework concurrency with explicit resource budgets and locks.

#### Scenario: Two compatible runs overlap

- **WHEN** two requests use compatible dependencies but different snapshots or mutable fixtures
- **THEN** they can reuse healthy infrastructure while preserving distinct code states, ports, data and results
- **AND** exclusive resources are isolated or serialized, including after interrupted runs
- **AND** a required fresh or native environment is not substituted with weaker isolation or a different OS

### Requirement: Report bounded results and verifiable evidence

The SDK and CLI SHALL produce compact reports by default and retain authorized diagnostic detail separately. Required validation SHALL bind evidence to exact code, configuration, policy, environment and executed scope.

#### Scenario: A required run is interrupted or cannot execute a test

- **WHEN** mandatory tests fail, are skipped, do not run, or evidence is stale or unverifiable
- **THEN** the run is not accepted as successful validation
- **AND** the response identifies the affected scope and gives a reusable report reference

#### Scenario: A project evaluates test optimization

- **WHEN** an operator compares targeted or parallel execution with a complete baseline
- **THEN** the reports expose per-phase durations, reuse and resource metrics, and differences in captured failures
- **AND** no performance threshold is asserted without reproducible measurements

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
