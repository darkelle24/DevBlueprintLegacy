---
schema_version: 1
id: DEC-006
type: decision
title: Skills-first
status: implemented
summary: Distribuer des compétences spécialisées à charger selon la tâche.
tags:
- ai-agents
- documentation
relations:
- type: relates_to
  target: DEC-005
created_on: '2026-11-30'
---

# Skills-first

## Décision

Une Skill fournit les procédures propres au projet, les commandes et les
références à consulter pendant la tâche. La découverte commence par le
nom et la description du front matter. Le plan indique les chemins à
charger au démarrage et à chaque étape. Les procédures détaillées restent
dans les références partagées.

Les règles universelles et les restrictions critiques restent dans
`AGENTS.md`. Un workflow compose les Skills et indique les contrôles
déterministes. Le catalogue CI vérifie les dépendances et les références.
[Conception des Agent Skills par Anthropic](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=e525d324840400f9d1a5cc9871a32348391c24440e290fd311794c9b1dc044d9 -->

## Tags

- [ai-agents](../tags/ai-agents.md)
- [documentation](../tags/documentation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=a5c271b6bfd2ee0978c71f5aa6f98183d8fb2f2044b16807df9756e2e5472467 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [deterministic-automation](deterministic-automation.md) |

<!-- blueprint:relations:end -->
