---
moved_from:
  path: docs/roadmap/M04/F10/tests/TEST-09733E4660944063.md
  sha256: 03fc496ae7356b9be24aae07be5a26ff8751ea00eb24367510b0550461b88a1d
status: draft
tags: []
relations:
- type: validates
  target: M004-F010
schema_version: 1
id: M004-F010:TEST-09733E4660944063
type: tests
owner: M004-F010
title: Vérifications des références du changelog
summary: Vérifications des références du changelog
created_on: '2026-12-04'
environment: Windows, PowerShell, Python 3.14.9
result: passed
executed: 56
passed: 56
failed: 0
skipped: 0
references:
- code/tests/integration/test_changelog_references.py
- code/tests/integration/test_changelog_timeline.py
- code/tests/integration/test_git_standard.py
- code/tests/integration/test_release_management.py
---

# Vérifications des références du changelog

## Résultats

- La suite ciblée a réussi ses 56 tests sur les références, le journal
  continu, le standard Git et la gestion des releases. Le dernier rejeu
  ciblé a réussi ses cinq tests, dont la stabilité de la provenance après
  un changement de catégorie.
- Le journal du projet compte 24 rubriques migrées et 46 références
  regroupées. Aucun doublon strict, lien cassé ou cas ambigu n’a été
  détecté. La simulation après application propose zéro changement.
- La comparaison avant/après confirme l’égalité du Markdown hors des
  rubriques migrées, des destinations et du registre hors du champ
  `reference_display`.
- `blueprint changelog validate`, `blueprint doc validate`,
  `blueprint roadmap validate` et `blueprint validate` ont réussi.

~~~powershell
python -m pytest code/tests/integration/test_changelog_references.py code/tests/integration/test_changelog_timeline.py code/tests/integration/test_git_standard.py code/tests/integration/test_release_management.py -m 'not network and not docker'
~~~

### Suite générale

Le premier passage de `python -m pytest code/tests -m 'not network and not
docker'` a réussi 165 tests. Il a signalé cinq erreurs d’accès lors de la
création de projets jetables et deux échecs. Six tests ont été sautés et
quatre tests réseau ou Docker ont été exclus.

Le test de classification du cycle natif a réussi en rejeu isolé.
L’essai Copier a été ajusté pour partir d’empreintes cohérentes avec
l’installation de la copie jetable. Il continue à vérifier que les
conflits sur les fichiers partagés sont signalés et que la mise à jour
préserve le code du projet.
Les sept cas signalés au premier passage ont réussi lors des rejeux
isolés depuis des chemins temporaires Windows plus courts.

## Limitations

Campagne exécutée sur la copie de travail Windows. Les liens externes sont
contrôlés syntaxiquement par la migration. Les outils de validation de la
CLI ont été installés dans un répertoire temporaire Windows pour éviter
la limite de longueur de chemin rencontrée lors du nettoyage de npm.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=a0fc5b6c776fbdacbab6ef48edf99c31ff7d0a37e9c8d48a9fc326d6c37b1150 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [M004-F010](../M004-F010.md) |

<!-- blueprint:relations:end -->
