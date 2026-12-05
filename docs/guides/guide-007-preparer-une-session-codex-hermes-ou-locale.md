---
schema_version: 1
id: GUIDE-007
type: guide
title: Préparer une session Codex Hermes ou locale
status: implemented
summary: Choisir un mode, un profil et des références avec les commandes locales.
tags:
- ai-agents
relations:
- type: relates_to
  target: DEC-008
- type: relates_to
  target: DEC-009
created_on: '2026-11-30'
---

# Préparer une session Codex Hermes ou locale

## Sélection et contexte

Activer le runtime dans `project.yml`. Le mode `autonomous` utilise un
workflow ou une Skill explicite. Le mode `guided` peut utiliser
`documentalist`. Le mode `constrained` exige un profil, par exemple
`classifier`. La préparation fournit les étapes et les chemins utiles.

~~~shell
blueprint agent plan --workflow feature --runtime codex
blueprint agent context documentalist --document ARC-001
blueprint agent context classifier --tag documentation --step propose
~~~

Un identifiant, un tag ou une recherche de métadonnées borne la sélection.
Le plan n’inclut aucun corps de document. Le budget exact affiché mesure
la section des références en octets UTF-8.

## Codex

Lancer depuis le projet approuvé. Codex découvre les Skills sous
`.agents/skills`. Utiliser `$blueprint-feature`
lorsque l’interface prend en charge l’invocation explicite.
[Documentation officielle Codex](https://developers.openai.com/codex/skills)

## Hermes

Activer Hermes, exécuter `blueprint setup`, puis consulter
`blueprint agent instructions --agent hermes`. Pour Hermes v2026.6.5 ou
ultérieur, approuver `.hermes/skills` avec `hermes skills trust`.
Ajouter le chemin absolu de `.agents/skills` à `skills.external_dirs`
dans le profil Hermes autorisé pour partager les Skills DevBlueprint.
Sur une version antérieure, configurer aussi `.hermes/skills`.
[Documentation officielle Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)

## Modèles locaux

Déclarer le modèle dans `config/agents.yml`. Cet exemple utilise un
identifiant à remplacer par le modèle configuré dans Hermes.

~~~yaml
schema_version: 1
models:
  local-example:
    runtime: hermes
    provider: ollama
    identifier: example-model
    capabilities: {structured_output: declared, tool_calling: unverified}
    context: {effective_input_tokens: 12000, reserved_output_tokens: 3000}
    mode: guided
    evaluation: {status: unverified}
~~~

Consulter `blueprint model show local-example` et préparer avec
`blueprint agent plan documentalist --model local-example`.
Les budgets de tokens restent déclaratifs sans tokenizer ni mesure du modèle.

Pour évaluer une configuration, consigner l’identifiant et la révision,
le runtime, les outils, les budgets et les résultats sur des tâches comparables.
Comparer sélection de Skills, respect des consignes, résultats des validations,
volume transmis et durée sur des tâches documentaires, d’analyse de logs,
de changelog et de développement limité. Mesurer les tokens et coûts depuis
le runtime lorsqu’ils sont disponibles.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=0c0a87de9adb5ed12738589b08e5617c4fd3b88d6a0ecf2b00517ceb4958587f -->

## Tags

- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=8ecd68b1a1d32d3deefe606d1b57f1677f6dafe980cf636d275bb12789d6a71f -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-008-generalist-first](../decisions/DEC-008-generalist-first.md) |
| Associé à | [DEC-009-capability-adaptive](../decisions/DEC-009-capability-adaptive.md) |

<!-- blueprint:relations:end -->
