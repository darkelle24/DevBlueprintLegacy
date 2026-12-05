---
schema_version: 1
id: REV-004
type: review
title: Validation du standard Git et des contrôles de release V0.1
status: implemented
summary: Validation locale de la distribution, de la traçabilité et des contrôles d'audit et de release.
tags: [git, changelog, release]
relations:
  - type: validates
    target: DEC-003
  - type: relates_to
    target: REV-003
evidence:
  - code/tests/integration/test_git_standard.py
  - code/tests/integration/test_updates.py
  - code/tests/integration/test_self_hosting.py
  - code/template/.github/workflows/git-standard.yml
  - code/template/.github/workflows/release-check.yml
  - openspec/specs/git-standard/spec.md
---

# Validation du standard Git et des contrôles de release V0.1

## Périmètre livré

La CLI Python utilise Git pour l'historique et une correspondance commune
pour valider les commits et les qualifications du changelog. Elle distingue
la révision affichée, la borne d'adoption et la période d'une transition
produit. Le template distribue le catalogue, la politique et son schéma,
le schéma d'audit, les instructions, les prompts Markdown, deux workflows
de contrôle et les tâches VS Code. Le projet conserve son changelog,
sa politique Git, sa documentation et ses hooks.

Les commandes `git status`, `git validate`, `git commit-message` et
`git hooks` couvrent le contrôle des messages et la gestion explicite
du hook. `changelog status`, `scan`, `validate` et `diff` exposent
l'état et les preuves Git. `changelog prompt`, `draft` et
`review-prompt` fournissent un contexte délimité. `audit status`,
`validate`, `prompt` et `correction-prompt` utilisent les rapports REV.
`release status`, `plan`, `check` et `prompt` évaluent le candidat.
La préparation du changelog reste éditoriale.
[Guide Git](../guides/git-standard.md)

Le dépôt a testé l'actualisation Copier sur une copie Git du socle 0.1.2
avec préservation de ses tâches personnelles, puis fusion ciblée de
VS Code. Le journal installé conserve ses notes éditoriales 0.1.0 et
0.1.1. Pour les deux commits existants sur main, le contrôle relève
une entrée détaillée et un commit de maintenance exempté. Le contexte
Git ne comporte aucun changement historique de la version 0.1.2.
[Changelog](../../CHANGELOG.md)

## Contrôles et preuves

- La suite sélectionnée hors dépendances externes a réussi sous Windows
  et sous Linux. Sous Windows, les deux tests optionnels npm et Docker
  ont également réussi.
- Les suites d'intégration vérifient Git réel sous Windows et Linux,
  notamment squash, rebase, merge classique, historiques incomplets,
  hooks et mise à jour Copier. Le merge de test regroupe fonctionnalités,
  corrections, performances, refactorisation, dépendances, configuration,
  documentation et tests.
- Les rapports de test synthétiques exercent le blocage P0/P1, le seuil
  P2, l'absence de rapport indépendant, l'obsolescence, la conservation
  des rapports et la résolution par contre-audit. Les tests simulent
  les données d'événement GitHub. Le dépôt publie une matrice CI de
  Python 3.11 à 3.14. Les exécutions locales utilisent Python 3.12.16.
- Le scénario `ExampleProject` crée un projet avec Copier, exécute
  `setup`, installe le hook et démontre son rejet d'un message invalide.
  Il réalise les commits d'initialisation et de version et un véritable
  merge. Il trouve trois entrées attendues dont un seul merge. Après
  rattrapage, les trois sont documentées et le commit réservé au journal
  est exempté. Codex et Hermes produisent le contexte de leurs instructions.
  La release de test est bloquée faute d'audit indépendant.
- OpenSpec valide la spécification `git-standard` en mode strict. Actionlint
  vérifie les workflows locaux et distribués. La CLI valide les contrats,
  le catalogue, les documents et la politique Git du dépôt racine.
- La construction locale produit la roue et l'archive source 0.1.2.
  L'inventaire de la roue correspond aux 69 ressources de distribution
  attendues. Markdownlint passe sur les 21 documents sélectionnés.

## Revue critique

- Les configurations locales sont conservées par la distribution. Les
  projets créés reçoivent le format détaillé. Les familles de projets
  déjà installées migrent en activant explicitement ce format après
  révision de leurs entrées. Les tests vérifient la préservation des
  personnalisations et des métadonnées du socle lors du rendu Copier.
- Une référence de commit repose sur un SHA complet, et le SHA abrégé
  doit se résoudre sans ambiguïté. Les liens locaux et les ancres
  Markdown usuelles sont contrôlés. La validité sémantique des liens
  et l'accessibilité des sites distants demandent une revue.
- La protection de l'historique vérifie les SHA documentés et le segment
  éditorial. Une maintenance qui corrige une entrée existante indique
  son motif dans le commit. La revue sémantique compare la correction au diff.
- Un rapport suivi dans Git peut déclarer un audit indépendant. La CLI
  vérifie sa structure et son rattachement au candidat. La vérification
  d'identité, d'indépendance réelle et de qualité des preuves demeure
  humaine. La version est contrôlée séparément du socle. La phase finale
  vérifie la preuve antérieure au changement et celle encore applicable
  à l'état final. Une substitution strictement limitée aux valeurs
  synchronisées permet de rattacher le changement au candidat audité.
- Les prompts évitent la copie des contenus Git et documentaires.
  Les événements sont déclaratifs. La rédaction automatique,
  l'orchestration d'agents, git-cliff et Release Please restent hors
  du périmètre de la stabilisation. Les décisions prises pendant
  l'implémentation figurent dans DEC-003.
  [Décision technique](../decisions/git-standard.md)

## Vérifications externes et audit indépendant

La configuration Copilot est expérimentale. Sa fusion JSON/JSONC est
testée et le guide décrit la vérification dans une session connectée.
Les nouveaux workflows ont été vérifiés localement. Leur exécution
sur GitHub et le comportement réel de Copilot restent à vérifier.
[Documentation VS Code](https://code.visualstudio.com/docs/agents/reference/ai-settings)

Pour l'audit indépendant V0.1, examiner depuis un contexte neuf les
preuves, la politique de branche, la migration d'un dépôt existant,
les limites du parseur de références et la résistance du rattachement
des contre-audits. L'activation d'Elephant Goldfish dépend du module
et des autorisations du projet. Cette revue d'implémentation consigne
les tests et la revue locale. L'audit indépendant de release et
l'accord humain restent en attente.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=4d28458057505de465b06478b334c3c4a9548e6ae5a6c14e9bb525ac69989a1b -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [git-standard — decisions](../decisions/git-standard.md) |
| Associé à | [git-standard — reviews](git-standard.md) |

<!-- blueprint:relations:end -->

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=67a046917362aaf2d8256ca6793033400407a05fa9856c5766595c97e9208b1f -->

## Tags

- [git](../tags/git.md)
- [changelog](../tags/changelog.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->
