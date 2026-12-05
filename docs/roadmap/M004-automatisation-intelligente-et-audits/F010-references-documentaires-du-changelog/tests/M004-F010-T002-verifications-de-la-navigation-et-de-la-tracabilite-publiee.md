---
moved_from:
  path: docs/roadmap/M04/F10/tests/TEST-E5A82D2E50D64A17.md
  sha256: cc0d15655b0e8e0e6870684d93cd84e1ab9247902edce7a96af28d5614e32e4a
status: draft
tags: []
relations:
- type: validates
  target: M004-F010
- type: relates_to
  target: M004-F010:REQ-D43156434C214411
schema_version: 1
id: M004-F010:TEST-E5A82D2E50D64A17
type: tests
owner: M004-F010
title: Vérifications de la navigation et de la traçabilité publiée
summary: Vérifications de la navigation et de la traçabilité publiée
created_on: '2026-12-04'
environment: Windows 11, Git natif, Python 3.14.9, VS Code 1.149.0
result: passed
executed: 11
passed: 11
failed: 0
skipped: 0
references:
- code/tests/integration/test_changelog_references.py
- code/tests/integration/test_changelog_timeline.py
- code/tests/integration/test_release_management.py
- code/tests/integration/test_release_roadmap.py
---

# Vérifications de la navigation et de la traçabilité publiée

## Résultats

- Le dernier rejeu ciblé sur les sources, après la revue, réussit 11 tests.
  Il couvre notamment la borne du tag précédent, la collision avec le titre
  du journal et le refus d’une redirection si le document importé a changé.
- Le scénario Git jetable distingue première validation, revalidation et état
  partiel. Le rattrapage d’une publication attestée conserve son titre et sa
  description après changement de la roadmap locale.
- Le test de rendu Markdown a vérifié cinq liens vers trois titres de version
  (collision de ponctuation, aller-retour et métadonnée `+build`). Le moteur
  de prévisualisation VS Code a produit les ancres attendues avec et sans
  Markdown Preview Github Styling 2.2.0. L’API de rendu GitHub a produit les
  mêmes permaliens sur le même exemple synthétique.
- Le projet enfant créé depuis la roue candidate a passé `validate
  --contracts-only`. Sur le journal du dépôt, `changelog validate` a reconnu
  29 entrées sur 29, dont un merge, sans erreur de référence.

## Limitations

- La suite élargie hors marqueurs `network` et `docker` a donné 181 succès,
  6 sauts, 4 désélections, un échec et une erreur. L’échec était un délai
  dépassé pour le statut d’audit ; l’erreur était un `FileNotFoundError`
  lors de l’initialisation Copier d’un projet de test. Un rejeu isolé des
  deux cas sur les sources a réussi. Le rejeu complet n’est pas vert.
- L’API GitHub ne remplace pas l’essai sur une page du dépôt après publication.
  Les liens ont été contrôlés dans le HTML du moteur VS Code ; aucun clic
  manuel dans une fenêtre de prévisualisation n’a été réalisé.
- La validation complète nécessite les modules externes installés. La
  tentative de `setup` dans l’enfant isolé a renvoyé une erreur d’E/S.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=1ae3cd54bbf694b2f0de7bd74152d7d83b051347fb82fc805ac1c7107d9e208d -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [M004-F010](../M004-F010.md) |
| Associé à | [M004-F010-P003-navigation-markdown-et-validations-publiees](../prompts/M004-F010-P003-navigation-markdown-et-validations-publiees.md) |

<!-- blueprint:relations:end -->
