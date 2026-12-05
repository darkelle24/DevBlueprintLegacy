---
moved_from:
  path: docs/roadmap/M04/F10/audits/AUD-E15F03F65838481A.md
  sha256: 3128aadf0a74782102c571c240b0f39863b604e41789b9556ad5cd3416858457
status: draft
tags: []
relations:
- type: relates_to
  target: M004-F010
- type: relates_to
  target: M004-F010:TEST-E5A82D2E50D64A17
- type: relates_to
  target: M004-F010:REQ-D43156434C214411
schema_version: 1
id: M004-F010:AUD-E15F03F65838481A
type: audit
owner: M004-F010
title: Audit de la navigation et de la traçabilité publiée
summary: Audit de la navigation et de la traçabilité publiée
created_on: '2026-12-04'
audit_type: functional
---

# Audit de la navigation et de la traçabilité publiée

## Constats

- Les liens générés dépendaient d’un `id` HTML contenant des points ; les
  titres natifs portent maintenant les liens internes. Les alias préservent
  les liens externes au format précédent.
- La migration préserve les entrées qualifiées : une redirection repose sur
  la provenance de l’import, le blob original et le contrôle de l’ancre.
- Le numéro déclaré et le déploiement ne sont pas assimilés à une publication.
  L’état de validation d’une version s’appuie sur le premier parent au tag,
  pas sur les données du répertoire de travail.

## Preuves

Une revue indépendante du diff a relevé trois écarts, reproduits avant
correction : le titre du journal pouvait absorber une ancre de version,
la génération ne revérifiait pas toujours une redirection persistée, et la
borne précédente utilisait le cutoff éditorial plutôt que le commit du tag.
Les trois tests de régression réussissent après correction. La génération
refuse désormais une redirection dont la provenance ne correspond plus.
La contre-revue en lecture seule a confirmé la correction des trois écarts.

La simulation et l’application ont contrôlé 26 rubriques. Aucune référence
n’a exigé une nouvelle migration et aucune publication historique n’a été
enrichie. Le second aperçu ne proposait aucune écriture. Les archives
`0.1.0`, `0.1.1` et `0.1.2` n’ont pas de preuve de publication ; `1.0.0` est
un déploiement non attesté comme publication. Aucun tag n’a été créé.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=29b12375fc7e67a2d571096bec379d1a54e6a58f3b443e7608e9cefbb9fdad61 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M004-F010](../M004-F010.md) |
| Associé à | [M004-F010-T002-verifications-de-la-navigation-et-de-la-tracabilite-publiee](../tests/M004-F010-T002-verifications-de-la-navigation-et-de-la-tracabilite-publiee.md) |
| Associé à | [M004-F010-P003-navigation-markdown-et-validations-publiees](../prompts/M004-F010-P003-navigation-markdown-et-validations-publiees.md) |

<!-- blueprint:relations:end -->
