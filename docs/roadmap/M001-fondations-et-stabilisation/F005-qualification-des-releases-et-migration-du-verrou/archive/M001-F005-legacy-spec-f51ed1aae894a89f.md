---
schema_version: 1
id: M001-F005:SPEC-F51ED1AAE894A89F
owner: M001-F005
type: specification
title: Gestion des releases
summary: Gestion des releases
status: archived
tags: []
relations:
- type: relates_to
  target: M001-F005
legacy_source:
  path: openspec/changes/release-management/specs/release-management/spec.md
  sha256: 05c83ad8bff24d0bc20f440f4f2e122f15485369b0c7148b82a98e687e1a6841
  byte_length: 2426
  mapped_title: Gestion des releases
---

# Gestion des releases

## ADDED Requirements

### Requirement: Distinguish versions and publication evidence

DevBlueprint SHALL compare versions using SemVer 2.0.0 and distinguish
declared, candidate, qualified, published and deployed versions.

#### Scenario: A draft targets a future version

- **WHEN** an operator simulates a new target
- **THEN** the report lists the target and its readiness without modifying version files, Git references or distant state

#### Scenario: An installed version has not been published

- **WHEN** an operator records deployment evidence without publication evidence
- **THEN** the deployment is visible independently of qualification and publication
- **AND** it does not allocate commits to a published version

#### Scenario: Record an official publication

- **WHEN** the operator supplies the attested date and publication URL for an exact, qualified first-parent tag
- **THEN** DevBlueprint records the immutable Git boundary, associates OpenSpec changes and generates notes and changelog
- **AND** pending commits after the tag are shown in `UNRELEASED` without a new target number
- **AND** repeating the same operation does not rewrite matching records or create Git refs

#### Scenario: Publication evidence is inconsistent

- **WHEN** a publication claims a missing tag, a mismatched version or a changed Git scope
- **THEN** reconciliation and changelog checks fail without claiming a verified publication

### Requirement: Preserve changelog history

DevBlueprint SHALL render its structured changelog deterministically and retain historical content and identifiers.

#### Scenario: Several publications and a new generation

- **WHEN** published versions span patches, minors and majors
- **THEN** the changelog groups them by major and minor, newest first
- **AND** commits appear once within first-parent publication bounds or as unpublished changes

#### Scenario: A child owns an existing changelog

- **WHEN** Copier updates the child
- **THEN** the child's changelog and source data remain under project ownership

### Requirement: Verify release evidence

DevBlueprint SHALL check associated changes, module compatibility and review evidence before declaring a candidate ready.

#### Scenario: A mandatory change is incomplete

- **WHEN** the selected release contains an unfinished mandatory OpenSpec change
- **THEN** the readiness report records a blocking check

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=fcdf8e85313699ce2f3e1d0c0cfbea2cc3ce1ceea364d42cfe1150768182c023 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F005](../M001-F005.md) |

<!-- blueprint:relations:end -->
