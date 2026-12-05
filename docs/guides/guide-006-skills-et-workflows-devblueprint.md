---
schema_version: 1
id: GUIDE-006
type: guide
title: Skills et workflows DevBlueprint
status: implemented
summary: Créer une Skill, l’enregistrer et composer des étapes validables.
tags:
- ai-agents
relations:
- type: relates_to
  target: DEC-006
- type: relates_to
  target: DEC-007
created_on: '2026-11-30'
---

# Skills et workflows DevBlueprint

## Définir et composer une Skill

Créer `.agents/skills/<id>/SKILL.md` avec `name` et `description` en
front matter. Décrire un besoin concret, les commandes, les références
et le résultat à valider. Les Skills de projet sont découvertes
localement. Déclarer leurs dépendances et leurs références dans
`config/agents.yml` pour une composition contrôlée. Le contrat installé
est `.blueprint/schemas/agent-catalog.schema.json`.

~~~shell
blueprint skill list
blueprint skill show blueprint-documentation
blueprint skill status --runtime codex
blueprint skill validate
blueprint workflow list
blueprint workflow plan feature --step verify
~~~

Un workflow déclare les Skills à précharger et les Skills requises ou
facultatives par étape. Les étapes indiquent leur condition et leurs
validations. Les sections de contenu sont lues par le runtime à la demande.
Tester un workflow en inspectant le plan et les commandes de validation.

Avant l’implémentation, enregistrez la demande originale avec
`blueprint roadmap record-prompt` après identification du périmètre. Voir les
[instructions de la roadmap](../../.blueprint/instructions/roadmap.md).

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=0c0a87de9adb5ed12738589b08e5617c4fd3b88d6a0ecf2b00517ceb4958587f -->

## Tags

- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=4cdf681a1fddf331c08991d0a5d29f29ae42aea5d52a8a2851d887960f5b3e0e -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-006-skills-first](../decisions/DEC-006-skills-first.md) |
| Associé à | [DEC-007-reuse-first](../decisions/DEC-007-reuse-first.md) |

<!-- blueprint:relations:end -->
