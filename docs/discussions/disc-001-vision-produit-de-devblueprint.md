---
schema_version: 1
id: DISC-001
type: discussion
title: Vision produit de DevBlueprint
status: proposed
summary: Finalité, principes et limites du socle DevBlueprint.
tags: [automation, ai-agents, documentation]
relations:
  - {type: relates_to, target: ARC-001}
  - {type: relates_to, target: DEC-005}
created_on: '2026-11-30'
---

# Vision produit de DevBlueprint

## Un socle commun pour des projets indépendants

DevBlueprint est un socle universel et modulaire pour créer, maintenir et
améliorer des projets logiciels indépendants. Il mutualise l’organisation,
les conventions documentaires, les contrats de données, les outils et Skills,
les validations, les processus Git, les migrations, les workflows, les audits,
les releases et les intégrations aux environnements de développement. Chaque
projet choisit son langage, son framework, son architecture applicative, ses
modules, ses agents, ses environnements, ses plateformes et ses politiques.
DevBlueprint consomme lui-même son socle. Resolver et HexGameGodot sont les deux
premières adoptions métier visées, dans cet ordre.

## Deterministic-first

**Chaque fois qu’une opération peut être effectuée de manière fiable par
un algorithme, l’IA doit appeler cet algorithme plutôt que réaliser elle-même
le travail.** La collecte des preuves, les contrôles, les transformations et
la génération de vues passent par des outils existants ou des services Python
réutilisables, testables et utilisables sans agent. Les sorties destinées aux
agents restent synthétiques par défaut. L’IA intervient dans la conception,
le raisonnement, la rédaction, l’analyse sémantique et la revue critique.
DEC-005 consigne la décision existante et l’ordre de sélection des outils.

## Skills-first

**Toute instruction spécialisée doit être placée dans une Skill réutilisable
ou une référence chargée à la demande. Seules les règles universelles, les
contraintes critiques et les instructions d’orientation doivent figurer dans
`AGENTS.md`.** Ce fichier reste court et conserve la sécurité, la protection des
fichiers, l’orientation, la validation essentielle et les procédures de secours.
Une Skill s’appuie sur une capacité réelle, appelle la CLI pour ses opérations
et charge ses références progressivement. Le contrat portable des Skills et
des profils est distribué dans le socle. DEC-006 fixe les règles du catalogue.

## Reuse-first

Privilégier un outil maintenu, compatible et vérifiable lorsqu’il répond
au besoin. Intégrer son interface et ses versions verrouillées. DEC-007
fixe les critères de provenance, de maintien et de portabilité.

## Generalist-first

Privilégier une session capable de composer les Skills. Différencier les
processus lorsque le contexte, les permissions, les ressources ou la
répartition du travail le justifient. DEC-008 explicite cet arbitrage.

## Capability-adaptive

Ajuster l’autonomie aux capacités évaluées, aux contraintes du runtime et
au risque de la tâche. Les modes, profils et budgets sont configurables
et peuvent être validés localement. DEC-009 décrit la résolution.

## Indépendance des agents et préservation

Codex et Hermes Agent sont les deux intégrations prioritaires. Les contrats
communs restent indépendants des fournisseurs. Les adaptateurs déclarent les
capacités effectivement prises en charge. Les modules peuvent contribuer aux
instructions et aux Skills selon leur activation et leur compatibilité.

Le projet reste propriétaire de son code, de ses documents et de sa
configuration. Préserver les personnalisations, l’historique Git et les
secrets. Demander l’autorisation pour les opérations privilégiées, les
changements globaux et les publications. Consigner les résultats effectivement
observés, réutiliser les processus existants et nettoyer les ressources de la
tâche. Sous Windows, utiliser PowerShell et les outils natifs, puis Docker
Desktop pour Linux ou l’isolation. L’invocation directe de WSL depuis la sandbox
Windows est interdite.

## Maturité des décisions

Les deux principes et les objectifs d’adoption cadrent la mission. Les
décisions historiques restent dans leurs documents DEC, avec leurs preuves
et leur niveau d’approbation d’origine. Les choix de contrat, de placement et
de priorité proposés dans DES-001 et DES-002 appellent un arbitrage humain.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=d5b55387cd8dad3e4abac38d8b371a8e61c00740dd72a6e62168aa9fa0c0d26a -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)
- [documentation](../tags/documentation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=c97461335c17865527ccd2fac532a01dd3bd24e975375eec957472417bf09e8d -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [deterministic-automation](../decisions/deterministic-automation.md) |

<!-- blueprint:relations:end -->
