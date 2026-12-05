---
schema_version: 1
id: DEC-008
type: decision
title: Generalist-first
status: implemented
summary: Privilégier une session généraliste et justifier les séparations de travail.
tags:
- ai-agents
relations:
- type: relates_to
  target: DEC-006
created_on: '2026-11-30'
---

# Generalist-first

## Décision

Un agent capable conserve la tâche et combine les Skills de conception,
développement, test et documentation dans une session. Une revue indépendante,
une isolation requise, des permissions distinctes ou un découpage réellement
parallèle peuvent justifier une autre session. Consigner le motif, le périmètre
et les preuves nécessaires au transfert.

Le modèle retenu dépend de la tâche et des résultats observés. La composition
progressive proposée par Anthropic justifie la réutilisation des procédures.
La qualité et le coût restent à mesurer pour chaque configuration.
[Présentation par l’équipe Anthropic](https://www.youtube.com/watch?v=CEvIs9y1uog)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=0c0a87de9adb5ed12738589b08e5617c4fd3b88d6a0ecf2b00517ceb4958587f -->

## Tags

- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=7e474d0b2c569aac0f8aae8672a370b08f195cd4d6e33b538a1e458fff66e9f2 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DEC-006-skills-first](DEC-006-skills-first.md) |

<!-- blueprint:relations:end -->
