---
schema_version: 1
id: DES-001
type: design
title: Roadmap globale de DevBlueprint
status: proposed
summary: Vision, générations M001 à M008 et correspondance avec les cycles historiques.
tags:
- automation
- documentation
- ai-agents
- release
relations:
- type: depends_on
  target: DEC-005
- type: relates_to
  target: DISC-001
- type: relates_to
  target: ARC-001
- type: relates_to
  target: REF-002
- type: relates_to
  target: DES-002
- type: relates_to
  target: DES-003
- type: relates_to
  target: DEC-002
- type: relates_to
  target: DEC-003
- type: relates_to
  target: DEC-004
- type: relates_to
  target: DEC-010
---

# Roadmap globale de DevBlueprint

DevBlueprint fournit un socle modulaire et auto-hébergé pour des projets
indépendants. Les [cinq principes de la vision produit](../discussions/DISC-001-vision-produit-de-devblueprint.md)
guident les choix techniques et la préparation du contexte.

## Générations

| Jalon | Cible majeure | Capacité attendue |
| --- | --- | --- |
| [M001](../roadmap/M001-fondations-et-stabilisation/M001.md) | 1.0.0 | Socle stable, distribution et récupération |
| [M002](../roadmap/M002-ecosysteme-doutils-integre/M002.md) | 2.0.0 | Contexte entre outils et fondations des tests universels |
| [M003](../roadmap/M003-environnement-ia-adaptatif/M003.md) | 3.0.0 | Environnement IA isolé et adaptatif par projet |
| [M004](../roadmap/M004-automatisation-intelligente-et-audits/M004.md) | 4.0.0 | Parcours de développement et de revue contrôlé |
| [M005](../roadmap/M005-industrialisation-et-maintenance/M005.md) | 5.0.0 | Maintenance et migrations industrialisées |
| [M006](../roadmap/M006-adoption-et-maturite-operationnelle/M006.md) | 6.0.0 | Gestion multiprojet éprouvée avec des pilotes |
| [M007](../roadmap/M007-devblueprint-studio/M007.md) | 7.0.0 | DevBlueprint Studio intégré |
| [M008](../roadmap/M008-ecosysteme-ouvert/M008.md) | 8.0.0 | Interfaces publiques et extensions tierces |

Le [manifeste](../../config/roadmap.yml) associe les cibles et les définitions.
Les définitions Markdown portent les états, critères, dépendances et preuves. Les mineures et patchs suivent l’ordre
effectif des livraisons. Une fois les fonctionnalités qualifiées et auditées,
le registre consigne le numéro proposé par la CLI et approuvé par un humain. Avec la CLI
construite depuis le checkout candidat, consulter `blueprint roadmap versions`,
`blueprint roadmap next` ou `blueprint roadmap show M002-F001`.
[Guide de bootstrap](../guides/bootstrap.md)

Le [moteur universel de tests](DES-109-moteur-universel-de-tests.md) commence
en M002 avec la réutilisation des environnements et la parallélisation. Il ne
modifie pas les critères de qualification de M001.

Le [cycle de développement natif](DES-110-cycle-de-d-veloppement-natif.md)
s’appuie sur les définitions normalisées, les dossiers et le contexte ciblé.
Les anciennes spécifications restent consultables comme archives.

## État et cibles proches

Le produit et le template déclarent `1.0.0`. Le socle `1.0.0` a été
adopté dans le dépôt auto-hébergé au commit `e51d8d7`. Cela atteste
l’adoption sur `main`, pas la qualification complète ni la publication
officielle. Le cycle V0.1 est clos ; la cible `0.2.0` est abandonnée.
La prochaine livraison après `1.0.0` n’est pas numérotée.

M001 reste actif pendant la qualification de la première majeure.
M001-F005 porte la migration et l’audit du candidat. M001-F008 porte la
qualification des interfaces stables. M001-F007 suit les essais du
workspace distant hors du périmètre de la release candidate.
REV-009 conserve les constats et preuves du cycle précédent.
[REV-009](../reviews/REV-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md)

La roadmap conserve les spécifications, tâches et relations natives. Le registre de releases et Git attestent
les livraisons. Les preuves existantes restent consultables après archivage.
[Sources historiques](../roadmap/archive/PROJECT-legacy-readme-a0de7fb8f21f4957.md) · [Changelog](../../CHANGELOG.md)

## Correspondance historique

| Ancien jalon | Nouvelle planification |
| --- | --- |
| `v0-1` · Fondations | M001 |
| `v0-2` · Modules | M002, premières livraisons envisagées en 1.x |
| `v0-3` · Profils et agents | M003 |
| `v0-4` · Workflows et revues | M004 |
| `v0-5` · Maintenance | M005 |
| `v0-6` · Adoption | M006 |
| `v0-7-0-9` · Consolidation | M001 pour les écarts bloquants, M005 et M006 pour la maintenance et les retours terrain |
| `v1-0` · Premier socle stable | M001 |
| `post-v1-0` · Évolutions possibles | M007 et M008, contexte avancé dans M002 et M003 |

L’ancien jalon de stabilisation incluait deux migrations pilotes. Les
essais représentatifs sur des enfants jetables deviennent un critère M001.
Resolver et HexGameGodot restent des pilotes M006 avec autorisations
distinctes. La correspondance concerne les intentions de planification.
Les versions historiques gardent leurs références.

## Clôture et évolution

Maintenant, qualifier le socle et ses outils. Ensuite, préparer les
définitions des prochaines fonctionnalités. Les jalons lointains
conservent leurs objectifs et dépendances jusqu’aux décisions de périmètre.

La clôture d’un jalon dépend de sa valeur intégrée, des preuves de qualité,
de la compatibilité, des corrections P0 et P1, de l’arbitrage des P2 et de
l’accord humain. Les risques de sécurité, migration et préservation
des données se traitent à chaque génération. Pour une majeure, documenter
le bilan de génération et les nouveautés propres à la release, puis
obtenir un audit indépendant avec Elephant Goldfish.
[Politique de versionnement](../decisions/DEC-010-versionnement-produit.md)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=47ef8eb7861c5db11d5fb39fbf95d2fc5422f6a17d59598aa439f17be85dd134 -->

## Tags

- [automation](../tags/automation.md)
- [documentation](../tags/documentation.md)
- [ai-agents](../tags/ai-agents.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=de61cbb0fbe8db161783a468e6c361dffe6ea76b920f8484b91d7cd851e4bddc -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Dépend de | [deterministic-automation](../decisions/deterministic-automation.md) |
| Associé à | [DISC-001-vision-produit-de-devblueprint](../discussions/DISC-001-vision-produit-de-devblueprint.md) |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [REF-002-cloture-de-la-v0-1](../reference/REF-002-cloture-de-la-v0-1.md) |
| Associé à | [DES-002-architecture-cible-des-extensions](DES-002-architecture-cible-des-extensions.md) |
| Associé à | [DES-003-espaces-developpement-distants](DES-003-espaces-developpement-distants.md) |
| Associé à | [self-hosting — decisions](../decisions/self-hosting.md) |
| Associé à | [git-standard — decisions](../decisions/git-standard.md) |
| Associé à | [documentation — decisions](../decisions/documentation.md) |
| Associé à | [DEC-010-versionnement-produit](../decisions/DEC-010-versionnement-produit.md) |

<!-- blueprint:relations:end -->
