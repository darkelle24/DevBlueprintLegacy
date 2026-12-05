---
schema_version: 1
id: DEC-010
type: decision
title: Versionner DevBlueprint par générations fonctionnelles
status: proposed
summary: Versionnement orienté produit, preuves de compatibilité et planification indépendante des publications.
tags: [release, changelog]
relations:
  - {type: relates_to, target: DEC-003}
  - {type: relates_to, target: REV-009}
---

# Versionner DevBlueprint par générations fonctionnelles

Une version majeure représente une évolution substantielle des capacités du
produit, issue de fonctionnalités complémentaires, d’une transformation
architecturale importante ou d’une rupture significative de compatibilité.
Les versions mineures livrent progressivement des évolutions ciblées,
utilisables, testées et documentées. Les patchs corrigent ou entretiennent
les capacités existantes dans les limites de la compatibilité annoncée.

Le format `MAJOR.MINOR.PATCH` garde la précédence SemVer. Le registre
`config/releases.yml` sélectionne `policy.versioning: product_evolution`
pour DevBlueprint. Un enfant peut choisir `semver_strict`. Une rupture
incompatible d’une interface publique stabilisée exige une majeure dans
les deux politiques. Avant 1.0.0, les règles du projet décrivent les
engagements et le format des changements. Un saut fonctionnel compatible
en version majeure est réservé à la politique orientée produit.

## Interfaces publiques et niveaux de compatibilité

- CLI documentée, options, codes de sortie et formats machine versionnés.
- Champs, formats et schémas documentés de projet, configuration, verrou,
  modules, propriété Copier, roadmap, registre, audit et documents.
- API Python explicitement documentée du SDK, points d’extension déclarés,
  workflows et conventions que consomment les projets enfants.
- Formats OpenSpec et outils verrouillés, dont les versions et le support
  suivent leurs contrats respectifs.

Le produit, le socle installé, la révision du template Copier, les schémas,
les contrats, les modules et les versions de leurs outils ou dépendances
ont chacun leur propre référence. Pour chaque changement sensible, consigner
les contrats affectés, les versions minimales, les dépréciations, l’impact
et le mode de migration. La version d’un schéma additif reste lisible par
les lecteurs qui acceptent ses extensions. L’usage d’un nouveau champ
nécessite la CLI qui le prend en charge.

## Décision de release

Une clôture de jalon propose une majeure quand les usages et les preuves
justifient la valeur de l’intégration. Les notes décrivent le gain depuis
la génération précédente et la nouveauté réellement introduite par cette
release. Le résumé demeure limité à cinq lignes.

Les patchs appellent une revue ciblée et des tests de non-régression.
Les mineures demandent un audit fonctionnel et une analyse d’impact.
Les majeures exigent une revue globale indépendante avec Elephant Goldfish,
une analyse d’architecture et un accord humain. Le risque peut renforcer
les contrôles de chaque niveau. L’opérateur identifie le candidat audité,
justifie les P2 et traite les P0 et P1. Une modification matérielle
demande une nouvelle qualification du candidat.

## Migration et historique

Tout changement de contrat, dépréciation, rupture ou action manuelle
est consigné au changelog. Les ruptures utilisent 💥 et `!` dans le sujet
Git, avec **BREAKING CHANGE** visible et un avertissement près du résumé.
Les migrations précisent la plage concernée, les composants, les effets,
le mode, les prérequis, la procédure et les preuves du test représentatif.

La preuve de migration est un fichier commité sur le candidat. Elle indique
l’outil existant, adapté ou créé, ou la procédure manuelle revue, puis les
résultats des tests représentatifs, de préservation et de récupération. Le
contrôle de release exige ces éléments pour une migration obligatoire.

## Numérotation selon les livraisons

Les jalons gardent leurs objectifs majeurs. Les fonctionnalités et tâches
OpenSpec gardent leurs identifiants pendant tout leur cycle de vie. Pour
attribuer une mineure ou un patch, choisir un lot dont les dépendances,
l’implémentation, les critères, les tests et la documentation sont validés.
Un rapport indépendant sur le candidat sans numéro clôt les écarts
bloquants. Sur accord humain, la CLI calcule puis réserve le numéro d’après
la version déclarée, les tags et les fiches du registre. Elle vérifie à
nouveau la disponibilité avant de créer le tag.

Le registre garde les cycles V0.1 et V0.2 et la fiche de la cible 0.2.0,
remplacée avant publication par 1.0.0. Les références publiées sont
attestées par Git.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=f796eaefab97f729ceecaf204b550c4378c76e04d0240463490c060f8abf6269 -->

## Tags

- [release](../tags/release.md)
- [changelog](../tags/changelog.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=8f9ba1111555a1a45acf4956d31aea89e1b2bea70cbd2a2a261a06932823127b -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [git-standard — decisions](git-standard.md) |
| Associé à | [REV-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0](../reviews/REV-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md) |

<!-- blueprint:relations:end -->
