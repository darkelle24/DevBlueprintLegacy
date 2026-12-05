---
moved_from:
  path: docs/roadmap/M04/F10/audits/AUD-D189337DBD2D4986.md
  sha256: b60e8d496fcb2a79f23db42e01a88792a8bb3fc091a30cb856746c29e28fefb2
status: draft
tags: []
relations:
- type: relates_to
  target: M004-F010
- type: relates_to
  target: M004-F010:TEST-09733E4660944063
schema_version: 1
id: M004-F010:AUD-D189337DBD2D4986
type: audit
owner: M004-F010
title: Auto-relecture des références du changelog
summary: Auto-relecture des références du changelog
created_on: '2026-12-04'
audit_type: functional
---

# Auto-relecture des références du changelog

## Constats

- **Moyen, corrigé** — La réécriture des entrées YAML qualifiées aurait pu
  invalider la comparaison aux tags de publication ou aux parents d’un
  merge. La migration mémorise uniquement la présentation des rubriques
  et valide la conservation de leurs destinations avant le rendu.
- **Faible, corrigé** — Deux fichiers nommés `PROMPT.md` peuvent partager
  aussi leur dossier `Fxx`. Le rendu remonte jusqu’au premier suffixe de
  chemin qui les distingue.
- **Moyen, corrigé** — Le validateur détaillé interprétait les nouvelles
  catégories de références comme des sections de changements. Les tests
  ont reproduit le refus à la saisie et au merge. La validation reconnaît
  désormais ces catégories dans la rubrique de références.
- **Faible, traité par signalement** — Les références cassées et les
  rubriques dont la syntaxe sort du format pris en charge sont conservées
  et listées dans le rapport de simulation.

## Preuves

La revue a été faite par l’auteur sur la copie de travail Windows.
Elle couvre le classificateur, les commandes de commit et de merge,
la publication par tag et la migration du journal existant.
Les résultats sont consignés dans le [rapport de tests](../tests/M004-F010-T001-verifications-des-references-du-changelog.md).

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=afe0580381ae360fb7f3e59d1a1ae350f55fce1e6d0b1601201c6fc5a1a18e20 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M004-F010](../M004-F010.md) |
| Associé à | [M004-F010-T001-verifications-des-references-du-changelog](../tests/M004-F010-T001-verifications-des-references-du-changelog.md) |

<!-- blueprint:relations:end -->
