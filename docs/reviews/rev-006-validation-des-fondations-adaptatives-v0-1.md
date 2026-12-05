---
schema_version: 1
id: REV-006
type: review
title: Validation des fondations adaptatives V0.1
status: implemented
summary: Consigner l’implémentation, ses preuves et les vérifications restantes.
tags: [automation, ai-agents]
relations:
  - {type: validates, target: ARC-001}
  - {type: validates, target: DEC-006}
  - {type: validates, target: DEC-007}
  - {type: validates, target: DEC-008}
  - {type: validates, target: DEC-009}
evidence:
  - blueprint.lock.yml
  - code/tests/integration/test_adaptive_foundations.py
  - openspec/specs/adaptive-foundations/spec.md
created_on: '2026-11-30'
---

# Validation des fondations adaptatives V0.1

## Périmètre

Relecture d’implémentation des fondations adaptatives V0.1 sur le
checkout de travail. Le socle racine et le template restent en 0.1.2.
Le contrôle porte sur la CLI, le SDK, les contrats, la distribution et
la configuration effective des outils. L’audit indépendant global,
le contre-audit et l’approbation du candidat de release restent requis.

## Constats

| Outil obligatoire | Version verrouillée | Intégration |
| --- | --- | --- |
| OpenSpec | 2.2.0 | npm verrouillé, génération officielle Core, validation stricte des spécifications et changements. |
| Markdownlint CLI2 | 0.24.2 | npm verrouillé, configuration en couches et recette Docker existante. |
| Lychee | 0.23.0 | Binaire officiel vérifié par SHA-256, liens locaux et fragments hors ligne, contrôle Internet configurable. |

Le catalogue distribue également Graphify, Obsidian, RTK, ccusage et
Elephant Goldfish sous forme de définitions planifiées. Les validateurs
requis s’appliquent au développement et à la CI. Les exécutables sont
installés pendant `setup` et partagés par version et cible compatibles.
Les applications de production utilisent leurs recettes propres.

Copier distribue dix Skills communes. La Skill documentaire existante
est complétée par contexte, exécution, Git, tests, fonctionnalité,
correction, release, audit et migration. Les instructions spécialisées
Git, documentation et exécution restent accessibles via leurs références.
Pour le développement et l’audit, les workflows indiquent validations
et conditions de passage. Les workflows disponibles sont `feature`,
`bugfix`, `release`, `audit`, `migration`, `documentation` et
`classification`.

`autonomous` compose les étapes sans profil. `documentalist` fournit un
profil guidé et `classifier` un profil encadré. Le contrat des modèles
documente capacités, identité, révision, preuve et budgets déclarés.
`skill`, `workflow`, `agent` et `model` exposent l’inspection locale des
contrats. `agent context` sélectionne des références dans le graphe
documentaire. Les Skills de module proviennent de la CLI OpenSpec.
Codex utilise `.agents/skills`. Hermes a besoin de sa configuration de
découverte et de la confiance du projet pour ses Skills natives.

## Preuves locales

| Contrôle | Environnement | Résultat |
| --- | --- | --- |
| Pytest avec les téléchargements de test, puis `setup` et `validate` | Linux x64 en conteneur, Python 3.12.16, Node.js 22.22.0 | 88 tests réussis. Le scénario Docker était réservé à son exécution dédiée. Validation du socle réussie. |
| `validate`, `doctor`, verrou et changelog | Windows x64, Python 3.12.16, Node.js 26.13.1 | Contrôles réussis sur le socle configuré dans le registre partagé. |
| Pytest avec les téléchargements de test | Windows x64 | 87 tests réussis sur 88. Un scénario a reçu un `PermissionError` pendant `setup`. Le rejeu ciblé a réussi ses 5 tests, et `setup` a repris dans le dossier initial. La cause exacte de l’erreur reste indéterminée. |
| Module Docker Markdownlint | Docker Desktop depuis Windows | 1 test réussi avec la recette verrouillée. |
| Roue, sdist et frontière de distribution | Windows, Python 3.12.16 | Construction réussie et 100 fichiers distribués vérifiés par `check_wheel.py`. |
| Contrôle statique des workflows et contributions IDE | Windows | Actionlint réussi et aucune dérive sur `vscode agents --plan`. |

- La migration Copier a été appliquée à une copie de l’ancien socle
  auto-hébergé. Le plan a promu OpenSpec et Lychee, conservé le verrou
  Markdownlint et signalé les fichiers partagés divergents. Les fichiers
  gérés ont été reportés depuis cette mise à jour. Le catalogue racine et
  les configurations du projet continuent d’utiliser leurs chemins existants.
  Les 74 fichiers gérés correspondent à la référence Copier et à la
  source du template.
- L’enfant Windows a installé les trois outils. Les tests vérifient la
  génération officielle pour Codex et Hermes, la réutilisation du registre,
  la préservation des tâches OpenSpec et d’une Skill d’équipe, ainsi que le
  diagnostic d’une destination Markdown locale absente.
- La démonstration a utilisé les commandes officielles OpenSpec pour
  créer, inspecter, valider et archiver un changement jetable. La
  préparation guidée et encadrée a utilisé un document généré dans l’enfant.
- Le catalogue livré renferme 1 249 octets de front matter natif pour les
  dix Skills. Le catalogue de résolution complet occupe 7 646 octets.
  `AGENTS.md` passe de 1 349 à 1 325 octets à la racine et de
  1 070 à 932 octets dans le template, à fins de ligne normalisées.
  Dans un plan `classifier` du dépôt, la section de références d’ARC-001
  occupe 265 octets UTF-8 avec un document. Ces tailles mesurent les
  fichiers et sorties, indépendamment du tokenizer et de la facturation.

## Limites et décisions de mise en œuvre

- Lychee utilise les artefacts publiés pour Windows x64 et Linux
  x64/arm64. Une cible Windows arm64 explicite indique une incompatibilité.
  OpenSpec et Lychee s’installent sur l’hôte ou dans un environnement de
  développement. Les recettes d’images applicatives n’embarquent ces
  outils que via une décision de projet.
- Le plan contient des références de documents et les contraintes
  déclaratives. Les limites d’itérations et la permission de déléguer
  s’appliquent à un futur exécuteur. La V0.1 refuse de préparer un profil
  demandant une isolation qu’elle ne peut garantir.
- Les outils, plans et workflows de CI sont utilisables sans service
  d’inférence. L’évaluation de modèles locaux, l’injection native des
  contextes, le lancement de sessions, les événements et Elephant
  Goldfish relèvent des jalons suivants. La découverte interactive
  par Codex et Hermes doit encore être vérifiée dans des sessions réelles.
- Le changelog rattache la roadmap et le chantier aux SHA correspondants
  dans l’historique de premier parent.

Les futures économies d’appels IA peuvent venir d’un rapport mécanique sur les
écarts de permissions, d’un inventaire des Skills réellement chargées et d’une
agrégation des preuves de test par outil, version et plateforme.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=f7ef31ce48cdcba667811d78dfc47a4bd36ab247fd61941906188fd110f93ea0 -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=c41ac2229072356dacc5e1a7c01ad72157adb0b77cff609eca307f0f60b4e9a7 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [architecture](../architecture/architecture.md) |
| Valide | [DEC-006-skills-first](../decisions/DEC-006-skills-first.md) |
| Valide | [DEC-007-reuse-first](../decisions/DEC-007-reuse-first.md) |
| Valide | [DEC-008-generalist-first](../decisions/DEC-008-generalist-first.md) |
| Valide | [DEC-009-capability-adaptive](../decisions/DEC-009-capability-adaptive.md) |

<!-- blueprint:relations:end -->
