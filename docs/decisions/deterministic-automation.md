---
schema_version: 1
id: DEC-005
type: decision
title: Déléguer les opérations déterministes aux outils
status: implemented
summary: Réserver l’inférence aux décisions sémantiques et réduire le contexte chargé par les agents.
tags: [automation, ai-agents]
relations:
  - {type: relates_to, target: DEC-001}
  - {type: relates_to, target: DEC-004}
---

# Déléguer les opérations déterministes aux outils

**Chaque fois qu’une opération peut être effectuée de manière fiable par
un algorithme, l’IA doit appeler cet algorithme plutôt que réaliser elle-même
le travail.**

Ce principe s’applique au cœur et au SDK DevBlueprint, aux modules, aux Skills,
aux scripts, aux intégrations Codex et Hermes, aux projets enfants et aux
outils futurs. Les traitements déterministes s’exécutent sans inférence IA.
Un humain ou une IA peut prendre en charge le travail sémantique. Dans un
flux mixte, le logiciel collecte et valide les preuves, puis contrôle les
entrées et sorties du travail sémantique.

## Choisir un outil

1. Utiliser une commande DevBlueprint existante.
2. Utiliser un outil ou un module déjà disponible.
3. Utiliser un script déterministe existant.
4. Choisir un outil standard approprié.
5. Ajouter une fonction réutilisable si la récurrence du besoin le justifie.
6. Réserver le raisonnement IA à la partie sémantique.

| Domaine | Travail déterministe | Travail sémantique |
| --- | --- | --- |
| Documentation | Validation, index, liens | Rédaction |
| Tags | Création et synchronisation | Choix des sujets |
| Git | Contrôle des messages et de l’historique | Rédaction des messages |
| Changelog | SHA, métadonnées et références | Description des changements |
| Release | Contrôle des versions et des preuves | Résumé et arbitrage |
| Audit | Collecte des preuves et exécution des tests | Analyse critique |
| Docker | Inventaire et vérification des dépendances | Architecture applicative |
| Migration | Transformation et validation des données | Adaptations fonctionnelles |
| Modules | Installation, configuration et permissions | Sélection des outils |

## Maîtriser le contexte

Les agents commencent par une commande ciblée, un résumé ou une recherche par
identifiant. Ils limitent la profondeur et le nombre de résultats, chargent
les ressources à la demande et regroupent les opérations cohérentes. Une Skill
courte indique les commandes et les conditions d’usage. Les sorties et
instructions d’outils prennent de la place dans le contexte. Le traitement
Python lui-même ne requiert aucune inférence.

Consignez un besoin récurrent dans la roadmap ou dans un changement OpenSpec
selon son niveau de maturité. Précisez l’opération, sa fréquence, les outils
disponibles, le coût actuel, le bénéfice et les risques attendus, ainsi que la
version envisagée. Une opération exceptionnelle peut rester traitée avec
l’outil standard.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=f7ef31ce48cdcba667811d78dfc47a4bd36ab247fd61941906188fd110f93ea0 -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=5a3553fd24d2806a292690f273de797cf19bd383785ae1bb11e7e58ef4a7e836 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [decisions](decisions.md) |
| Associé à | [documentation — decisions](documentation.md) |

<!-- blueprint:relations:end -->
