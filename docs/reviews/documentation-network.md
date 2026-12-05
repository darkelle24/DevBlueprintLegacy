---
schema_version: 1
id: REV-005
type: review
title: Validation du réseau documentaire V0.1
status: implemented
summary: Revue locale du moteur Markdown, des intégrations et des performances sur Windows.
tags: [documentation, automation]
relations:
  - {type: validates, target: DEC-004}
  - {type: validates, target: DEC-005}
  - {type: relates_to, target: GUIDE-005}
evidence:
  - code/tests/integration/test_doc_network.py
  - code/development/benchmark_documentation.py
---

# Validation du réseau documentaire V0.1

## Résultat et décisions techniques

Le moteur Python réutilise les contrats Markdown, la validation de projet
et le verrou DevBlueprint. Le front matter YAML porte les identifiants,
les métadonnées et les relations. Les fiches de tags ont un schéma distinct.
La synchronisation crée les fiches nécessaires, scelle les sections générées,
calcule les backlinks et maintient un index JSON accompagné du rapport de
validation. La recherche lit les métadonnées courantes et ouvre le corps
uniquement avec `--content`. Aucune opération du moteur n’appelle une API IA.

Les choix faits pendant l’implémentation sont les tags plats, un index JSON
unique pour les documents et les tags, des cibles externes HTTPS déclarées,
des backlinks Markdown désactivés par défaut et un cache d’empreintes local
pour `--changed`. Les tags inutilisés et leurs descriptions sont conservés.
La validation refait le contrôle des blocs et vérifie la fraîcheur des
artefacts présents. Les deux artefacts restent facultatifs sur un clone
propre. [Contrats V0.1](../reference/contracts.md)

Les commandes principales sont `doc new`, `doc find`, `doc show`,
`doc search`, `doc relations`, `doc backlinks`, `doc graph`, `doc context`,
`doc sync`, `doc index` et `doc validate`. Le groupe `tag` propose
`list`, `show`, `create`, `sync`, `validate` et `unused`.
`doc sync-links` conserve le même service de synchronisation.
[Guide et référence CLI](../guides/documentation.md)

## Intégrations et vérifications locales

- Le réseau a été synchronisé sur le dépôt DevBlueprint. La seconde passe
  a réécrit zéro fichier. `blueprint validate`, `doc validate`, Markdownlint
  et la validation du changelog ont été exécutés sur le projet. Le contenu
  manuel des notes existantes a été contrôlé dans le diff, y compris les
  ajouts de tags Git, changelog et release aux documents concernés.
- Sous Windows, 81 tests distincts ont réussi sur les différents passages,
  dont 20 pour le réseau documentaire. Les tests Git de hook et de clonage
  local ont réussi dans l’environnement natif après un refus d’accès dans
  la sandbox. Les scénarios qui nécessitent le réseau npm et Docker ont
  été exclus.
- Des projets jetables ont vérifié la génération et la mise à jour réelles
  avec Copier, le déplacement d’un document par ID, la conservation des
  octets manuels, le contrôle en lecture seule et l’équivalence du mode
  incrémental.
- La distribution et la sélection de la Skill ont été vérifiées pour les
  deux déclarations d’agent. Le chargement interactif de la Skill dans
  Codex et Hermes reste à vérifier. Hermes exige l’approbation du projet.
- Les tâches VS Code ont été fusionnées dans des fichiers JSONC personnalisés.
  Les commandes appelées ont été testées dans la CLI. L’exécution depuis
  l’interface VS Code reste à vérifier.
- Les liens Markdown standards ont été vérifiés sur disque. Obsidian peut
  utiliser ces liens et leurs backlinks natifs. Les types de relation
  figurent dans les tables Markdown et l’index JSON. L’ouverture dans
  Obsidian reste à vérifier.
- La spécification OpenSpec a passé la validation stricte locale. Les
  workflows ont été contrôlés par actionlint. Leur exécution distante et
  la matrice Linux restent à vérifier. Le moteur Docker Desktop était
  indisponible durant cette session.

## Mesures sur Windows

Un passage sur Windows natif avec Python 3.12.16 et des projets Copier
temporaires. Chaque document avait deux tags et une relation. Les
durées incluent le passage par la CLI Python dans le même processus.
`Index` désigne la reconstruction de l’artefact JSON.

| Documents | Initial (s) | Complet stable (s) | Incrémental stable (s) | Complet après titre (s) | Incrémental après titre (s) | Index (s) | Recherche (s) | Contexte (s) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 0,323 | 0,239 | 0,107 | 0,182 | 0,138 | 0,144 | 0,063 | 0,061 |
| 100 | 1,106 | 0,857 | 0,323 | 0,386 | 0,387 | 0,318 | 0,131 | 0,120 |
| 500 | 4,598 | 3,046 | 1,118 | 1,181 | 1,165 | 1,144 | 0,488 | 0,489 |
| 1 000 | 7,455 | 4,784 | 2,116 | 2,152 | 2,128 | 2,119 | 0,865 | 0,878 |

| Documents | Écritures initiales | Écritures stables | Écritures après titre | Index (octets) | Recherche JSON (octets) | Contexte JSON (octets) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 24 | 0 | 5 | 8 848 | 5 041 | 2 828 |
| 100 | 124 | 0 | 5 | 68 843 | 4 940 | 2 830 |
| 500 | 524 | 0 | 5 | 326 243 | 4 940 | 2 831 |
| 1 000 | 1 024 | 0 | 5 | 647 994 | 4 940 | 2 832 |

Pour les deux modes, le nombre d’écritures inclut les artefacts et le
cache. Les sorties de navigation sont bornées à dix documents avec une
profondeur de deux pour le contexte. Cette mesure compte des octets.
L’effet sur les tokens ou le coût d’inférence reste à mesurer.

Reproduisez les mesures avec `python code/development/benchmark_documentation.py`
depuis un environnement où le candidat DevBlueprint est importable.

## Revue critique et périmètre de l’audit indépendant

La synchronisation prépare le lot avant écriture, contrôle la portée des
chemins et annule les écritures appliquées si une erreur interceptée survient.
Une interruption brutale peut laisser plusieurs fichiers à des étapes
différentes. Le contrôle en lecture seule indique la dérive et une nouvelle
synchronisation recalcule les vues. Le verrou coordonne les commandes
DevBlueprint. Un éditeur externe reste libre de modifier les fichiers.
Les empreintes protègent les zones générées contre les éditions accidentelles.

Les tags hiérarchiques, le renommage et la fusion automatiques, les adaptateurs
Graphify et Obsidian avancés et le moteur de déclencheurs sont reportés.
Les commandes en lecture seule peuvent être ajoutées à un hook de projet
existant. Le fournisseur CI GitHub doit configurer une référence de package
candidate approuvée.

Pour l’audit indépendant, examiner l’interruption pendant les écritures,
les courses avec les éditeurs externes, les chemins et liens sur Linux et
Windows, l’évolution des formats d’artefacts, le lancement réel des tâches
VS Code et le chargement de la Skill dans les deux agents. L’intégration
Elephant Goldfish du projet dépend d’un module encore absent du catalogue
actif. Cette revue est une revue locale d’implémentation.

Les prochains gains déterministes à étudier sont le contrôle des liens
Markdown manuels, la génération de références Git à partir d’ID validés et
la collecte des versions et preuves multiplateformes pour les audits.
Le jugement sur la pertinence de ces preuves et références reste sémantique.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=17444cdf125e97fa305d42d22820911ca15e4c89fa36a50b2fe588903e7cbddb -->

## Tags

- [documentation](../tags/documentation.md)
- [automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=6d0df3a636c6153728cf824399e64767c05ab7b42a4caeec12e3af75f67d65f7 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [documentation — decisions](../decisions/documentation.md) |
| Valide | [deterministic-automation](../decisions/deterministic-automation.md) |
| Associé à | [documentation — guides](../guides/documentation.md) |

<!-- blueprint:relations:end -->
