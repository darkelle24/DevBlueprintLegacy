---
schema_version: 1
id: DEC-003
type: decision
title: Standard Git Gitmoji et changelog de premier parent
status: implemented
summary: Choix de contrat, validation, couverture et préparation des releases.
tags: [git, changelog, release]
relations:
  - type: relates_to
    target: DEC-002
---

# Standard Git Gitmoji et changelog de premier parent

- Le format combine le catalogue officiel Unicode et Conventional Commits.
  Le mapping est défini dans `.blueprint/git/defaults.yml`. Le schéma
  autorise des valeurs par projet. Le symbole Docker 🐳 demandé par le
  cahier des charges est une extension DevBlueprint. Il est absent de
  l'instantané officiel retenu. [Catalogue Gitmoji](https://github.com/carloscuesta/gitmoji/blob/5b1f5f5c1042437127cacd1f6777aa2c10306972/packages/gitmojis/src/gitmojis.json) ·
  [Conventional Commits](https://www.conventionalcommits.org/en/)
- Python et Git assurent le contrôle local et la CI. Commitlint accepte des
  préréglages de parseur, mais il faudrait y maintenir l'adaptateur Gitmoji
  et introduire Node pour la seule validation Git. pre-commit peut lancer les
  contrôles du projet, mais ce socle utilise le hook Git natif comme option
  explicite. [Commitlint](https://commitlint.js.org/reference/configuration.html) ·
  [pre-commit](https://pre-commit.com/) · [Hooks Git](https://git-scm.com/docs/githooks)
- Le changelog reprend les sections éditoriales de Keep a Changelog et les
  associe au premier parent Git. Une contribution au changelog décrit le
  diff et son impact. Les parseurs et modèles de git-cliff conviennent à
  un brouillon facultatif. Release Please ouvre des PR de release et demande
  une politique d'autorisation distincte avant toute adoption.
  [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) ·
  [git-cliff](https://git-cliff.org/docs/configuration/git/) · [Release Please](https://github.com/googleapis/release-please/blob/main/docs/design.md)
- Par défaut, un manque de couverture déclenche un avertissement après push.
  Le contrôle de release l'interdit. La version du produit est distincte
  du socle, et la CLI n'effectue aucune incrémentation ou publication.
  [Semantic Versioning](https://semver.org/)
- Le format SHA, l'ordre décroissant, la portée de l'exemption, le choix
  Python et le passage manuel au candidat de stabilisation 0.1.2 sont des
  décisions d'implémentation prises sans approbation humaine distincte.

Les événements `commit.before`, `commit.after`, `push.completed`,
`merge.completed`, `changelog.before_update`, `changelog.completed`,
`changelog.before_review`, `audit.before`, `audit.completed`,
`release.before`, `release.before_approval`, `release.approved` et
`release.completed` sont déclarés dans le catalogue. Les futurs modules
pourront annoncer les événements compatibles. Le projet choisira le
déclencheur et les conditions. Un appel IA demandera sa propre autorisation.

## Stabilisation du changelog et de la release

- La structure détaillée s'applique aux nouveaux projets. Les projets en
  place conservent le format antérieur jusqu'à une migration explicite.
  Le contrôle d'ancres et de cibles locales évite une dépendance à un
  linter réseau. Le format machine est le Markdown qualifié lui-même.
- Le lecteur Git natif fournit la chaîne et le premier parent. Une
  bibliothèque Git supplémentaire reproduirait les opérations déjà
  nécessaires au hook et à la distribution. Le diff demeure la source de
  preuve des revues. Les prompts transmettent les commandes et bornes
  Git afin de limiter le contexte et le risque d'y copier des secrets.
- Les audits sont des documents REV avec une extension validée. Les
  rapports finalisés sont conservés. Un contre-audit ultérieur cite les
  constats d'origine qu'il a vérifiés. La preuve s'applique à un SHA exact
  puis, pour la préparation finale, aux seuls ajouts de rapports, au
  rattrapage admissible et à la substitution de version synchronisée.
  L'accord humain est explicite. La signature et l'identité du réviseur
  relèvent de la politique de projet.
- Le socle conserve une CLI Python et deux workflows en lecture seule.
  L'automatisation existante de publication d'images conserve son activation
  séparée. L'adaptation du format, le stockage REV et la comparaison
  stricte des sources sont des décisions prises pendant l'implémentation.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=d251e236a2822351a2d0a9f1bb743cd3d42f62a95c6788b5437e93427cd90c19 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [self-hosting — decisions](self-hosting.md) |

<!-- blueprint:relations:end -->

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=67a046917362aaf2d8256ca6793033400407a05fa9856c5766595c97e9208b1f -->

## Tags

- [git](../tags/git.md)
- [changelog](../tags/changelog.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->
