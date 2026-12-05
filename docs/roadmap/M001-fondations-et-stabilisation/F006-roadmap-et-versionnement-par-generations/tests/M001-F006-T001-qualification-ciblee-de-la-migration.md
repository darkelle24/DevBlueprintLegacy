---
status: active
tags: []
relations:
- type: validates
  target: PRM-4F021A5EF061BB7D4C5671CD70C068EC72DBED9DD353554F9B3BCAABB676AE21
schema_version: 1
id: M001-F006:TEST-2E5BC5A3F7914879
type: tests
owner: M001-F006
title: Qualification ciblée de la migration
summary: Qualification ciblée de la migration
created_on: '2026-12-04'
sequence: 1
git_revision: b21b9955ddec03ccd43f94459afc08f7b8d8b8da
result: passed
environment: Windows 11, Python 3.14.9
executed: 16
passed: 16
failed: 0
skipped: 0
references:
- code/tests/integration/test_roadmap_structure.py
- code/tests/integration/test_prompt_recording.py
- code/tests/integration/test_release_roadmap.py
- code/tests/integration/test_changelog_references.py
---

# Qualification ciblée de la migration

- Début UTC : 2026-12-04T17:11:47.611440+00:00
- Fin UTC : 2026-12-04T17:12:55.774332+00:00
- Plateforme : Windows 11, Python 3.14.9
- Révision de base : `b21b9955ddec03ccd43f94459afc08f7b8d8b8da`
- Candidat : arbre local non commité.
- Empreinte SHA-256 des entrées de cette campagne : `414b907270677ea353d617fb168b28537de38e5bfd8f4fae6a7790c38857d6d7`.
- Sortie Pytest : 0 ; durée rapportée : 65.401 secondes.
- Exécutés : 16, réussis : 16, échoués : 0, ignorés : 0.
- Rapport JUnit conservé temporairement dans le répertoire de travail Hermes, hors dépôt.

Commande (hors chemins temporaires et options de restitution) :

~~~shell
python -m pytest -n 2 -q code/tests/integration/test_roadmap_structure.py code/tests/integration/test_prompt_recording.py code/tests/integration/test_release_roadmap.py code/tests/integration/test_changelog_references.py
~~~

Les tests hors sélection ne sont pas déclarés réussis par ce rapport.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=01b85ad1787125c57390e68481a562d6253fc630a5cc7046767d0f34f2c74e16 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [PROJECT-P001-migration-globale-de-la-roadmap-et-tracabilite-documentaire](../../../prompts/PROJECT-P001-migration-globale-de-la-roadmap-et-tracabilite-documentaire.md) |

<!-- blueprint:relations:end -->
