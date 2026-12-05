---
status: draft
tags: []
relations:
- type: relates_to
  target: M001-F003
- type: relates_to
  target: M001-F006
schema_version: 1
id: M004-F010:TEST-464DD2E6FB9E47C9
type: tests
owner: M004-F010
title: Vérifications de l’archivage majeur et de la réparation des liens
summary: Vérifications de l’archivage majeur et de la réparation des liens
created_on: '2026-12-05'
sequence: 3
result: inconclusive
environment: Windows 11, Python 3.14.9, vrais dépôts Git
executed: 28
passed: 28
failed: 0
skipped: 0
references:
- code/tests/integration/test_document_links.py
- code/tests/integration/test_changelog_references.py
- code/tests/integration/test_changelog_timeline.py
- code/tests/integration/test_git_standard.py
- code/tests/integration/test_release_management.py
---

## Périmètre vérifié

Essais dans des dépôts Git réels sous Windows 11 avec Python 3.14.9.
Les résultats portent sur le worktree candidat, pas sur une publication ni
sur une qualification attachée à un SHA.

- 24 tests ciblés réussis sur le moteur de liens, les références du journal,
  la navigation et la consolidation. Quatre contrôles complémentaires ont
  réussi sur le hook Git réel, l’intégration VS Code/Copier, la préparation
  de release et la protection de l’historique. Le hook rejette une cible non
  indexée sans modifier l’index. Un test rejoué avec les transitions V1→V2→V3
  vérifie la navigation entre archives, le lien entrant depuis un document
  et l’exemption d’un commit de maintenance dont les vues sont canoniques.
- La roue candidate a généré un projet enfant ; `validate --contracts-only`
  y réussit. La Skill commune, le contrôle CI et les sept tâches VS Code sont
  présents. Aucun test de mise à jour d’un ancien enfant n’est attesté ici.
- La suite élargie a expiré après dix minutes. Les deux échecs visibles ont
  ensuite été corrigés et les tests concernés sont passés dans la suite ciblée.
- `validate --contracts-only`, `changelog validate` et la vérification Lychee
  locale réussissent sur DevBlueprint. `validate` reste bloqué par
  l’installation Windows de Markdownlint, qui échoue au nettoyage du cache npm.

## Migration du changelog

31 SHA ont été conservés à l’identique et dans le même ordre : 15 entrées V1
et 16 entrées V0. La comparaison normalisée a retrouvé les 108 lignes de
changements qualifiés et les 61 destinations de référence ; 21 intitulés ont
changé. Le registre ne diffère que dans `reference_display`. La seconde
normalisation ne prévoit aucune réécriture. Trois versions historiques V0
restent sans attestation de publication ; le déploiement V1.0.0 n’est pas
converti en publication.

Le contrôle des changements de cette livraison ne trouve aucune réparation à
faire. Le contrôle global relève neuf liens périmés dans le fichier
`PROJECT-legacy-readme-a0de7fb8f21f4957.md` : l’archive est conservée à l’identique.

## Mesures

Médianes de trois prévisualisations par mode, depuis la roue candidate, dans un
projet synthétique. Trois renommages pour `changed`, `commit HEAD` et `all` ;
un renommage pour `move`. « Analysés » désigne les fichiers transmis au parseur,
pas tous les fichiers lus par le filtre textuel.

| Markdown sans rapport | Mode | Durée médiane | Fichiers analysés |
| --- | --- | --- | --- |
| 100 | `changed` | 1,129 s | 6 |
| 100 | `move` | 0,770 s | 2 |
| 1 500 | `changed` | 3,509 s | 6 |
| 1 500 | `move` | 3,236 s | 2 |
| 1 500 | `commit HEAD` | 4,114 s | 6 |
| 1 500 | `all` | 4,567 s | 1 557 |

Le coût de lecture du projet reste visible avec des fichiers sans rapport.
Ces mesures ne couvrent pas les grands historiques, le coût des recherches
anciennes ni Linux.

## Limites

Le moteur ne couvre pas tous les formats ni toutes les syntaxes Obsidian ou
Markdown. Les changements d’identifiants et les sections générées relèvent
encore du réseau documentaire ; les chemins Python ambigus sont signalés sans
réécriture. La résolution historique repose sur Git et ne dispose pas de
cache SQLite persistant. Le contrôle de publication ne se substitue pas à
une validation sur la branche principale, et la projection suit la branche
analysée. Les vérifications de concurrence et la migration d’anciens enfants
restent à compléter.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=3663f4ab3ffe0c4e52c02f71e315afcb9d4bc2de023fe3a39edf14168e61a22c -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M001-F003](../../../M001-fondations-et-stabilisation/F003-reseau-documentaire/M001-F003.md) |
| Associé à | [M001-F006](../../../M001-fondations-et-stabilisation/F006-roadmap-et-versionnement-par-generations/M001-F006.md) |

<!-- blueprint:relations:end -->
