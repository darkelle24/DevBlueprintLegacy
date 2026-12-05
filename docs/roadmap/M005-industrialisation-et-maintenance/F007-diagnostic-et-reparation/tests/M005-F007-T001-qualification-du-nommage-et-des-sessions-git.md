---
status: draft
tags: []
relations:
- type: relates_to
  target: M005-F007
- type: relates_to
  target: M001-F009
- type: relates_to
  target: M004-F010
- type: relates_to
  target: PRM-E7E88963A4BE2539E34FEDBB66D983567E1FF3ACE7B47006761EF2A9BA6D9882
schema_version: 1
id: M005-F007:TEST-179A0EAC2ECD4F02
type: tests
owner: M005-F007
title: Qualification du nommage et des sessions Git
summary: Qualification du nommage et des sessions Git
created_on: '2026-12-05'
sequence: 1
environment: Windows, Python 3.14.9, Git 2.56.1
executed: 9
passed: 9
failed: 0
skipped: 0
result: passed
updated_on: '2026-12-05'
---

# Qualification du nommage et des sessions Git

## Migration du dépôt

Le plan a annoncé 8 renommages de jalons, 96 de fonctionnalités et 24 corrections de noms de fichiers. Le premier passage a réparé 262 références. Les reprises ciblées ont actualisé 16 chemins supplémentaires, y compris les liens de brouillons de revue et les champs de preuves. Deux références dans des archives dont le contenu est protégé gardent leur destination historique. Le contrôle de nommage ne propose plus d’opération.

La référence M001-F006-P002 utilise maintenant le nom du prompt PROJECT-P002. La CLI a recalculé le sceau de la section générée. Le registre de changelog conserve ses entrées et projette les chemins corrigés dans le journal courant et l’archive de la V0. Les empreintes des quatre prompts originaux et des vingt-cinq archives à contenu hérité ont été vérifiées.

## Essais sous Windows

Python 3.14.9 avec Git 2.56.1. Les quatre tests d’intégration ciblés ont vérifié la création de dossiers descriptifs, la limite de mots, les renommages imbriqués et de casse, la préservation des libellés manuels, les sessions à un ou deux commits fonctionnels, un changement indépendant, la validation de la couverture et le rejet d’un faux trailer.

Un second lot de cinq tests a vérifié la création et la migration d’un projet enfant avec Copier, la préservation de ses fichiers partagés et la réparation issue d’un ancien commit dont la destination avait été déplacée de nouveau. La copie de qualification utilise un chemin temporaire court sous Windows.

La commande `blueprint validate` a réussi après installation temporaire des versions verrouillées de Lychee et Markdownlint. Les cas Linux et Docker restent à qualifier.

## Mesure comparative

Le banc `python code/development/benchmark_documentation.py --maintenance` traite deux déplacements et deux liens dans un dépôt jetable. Les mesures couvrent la maintenance documentaire et excluent la création des commits et du changelog.

| Mesure | Après chaque commit | Fin de session |
| --- | ---: | ---: |
| Exécutions | 2 | 1 |
| Appels Git | 14 | 9 |
| Fichiers dont les références ont été analysées | 4 | 116 |
| Écritures de fichier | 2 | 1 |
| Liens réparés | 2 | 2 |
| Volume JSON, en octets | 551 | 335 |
| Durée, en secondes | 2,623 | 2,178 |

Le mode global a analysé davantage de fichiers et a mutualisé l’écriture du document comportant les deux liens. Les durées sont celles d’un seul essai.

Sur une copie de la révision précédant la migration, l’inventaire et le calcul des 128 renommages ont pris 6,163 s. Le calcul des 278 réparations a pris 7,271 s. Sur le dépôt migré, le rendu et la comparaison des vues du changelog ont pris 26,659 s et n’ont proposé aucune écriture.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=d5e176c42fe5e07b8ddee2bf005de3d14fa3f0ef98c6d65c91e5dcb7165dc593 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M005-F007](../M005-F007.md) |
| Associé à | [M001-F009](../../../M001-fondations-et-stabilisation/F009-gouvernance-git-et-historique/M001-F009.md) |
| Associé à | [M004-F010](../../../M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/M004-F010.md) |
| Associé à | [PROJECT-P003-normalisation-documentaire-maintenance-automatique-et-orches](../../../prompts/PROJECT-P003-normalisation-documentaire-maintenance-automatique-et-orches.md) |

<!-- blueprint:relations:end -->
