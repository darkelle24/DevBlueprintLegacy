---
schema_version: 1
id: REF-002
type: reference
title: État et clôture de la V0.1
status: proposed
summary: Preuves, écarts et travaux de clôture des fondations DevBlueprint.
tags: [automation, documentation, git, changelog, release, ai-agents]
relations:
  - {type: relates_to, target: ARC-001}
  - {type: relates_to, target: REF-001}
  - {type: relates_to, target: DEC-002}
  - {type: relates_to, target: DEC-003}
  - {type: relates_to, target: DEC-004}
  - {type: relates_to, target: DEC-005}
  - {type: relates_to, target: GUIDE-002}
  - {type: relates_to, target: GUIDE-004}
  - {type: relates_to, target: GUIDE-005}
  - {type: relates_to, target: REV-001}
  - {type: relates_to, target: REV-002}
  - {type: relates_to, target: REV-003}
  - {type: relates_to, target: REV-004}
  - {type: relates_to, target: REV-005}
  - {type: relates_to, target: REV-006}
  - {type: relates_to, target: REV-007}
evidence:
  - project.yml
  - pyproject.toml
  - blueprint.lock.yml
  - code/template/.blueprint/VERSION
  - code/src/devblueprint/cli.py
  - openspec/specs/self-hosting/spec.md
  - openspec/specs/git-standard/spec.md
  - openspec/specs/documentation-network/spec.md
created_on: '2026-11-30'
---

# État et clôture de la V0.1

## Point de départ

Le constat porte sur le code suivi à `b0429f5` et le socle racine utilisé
lors de la consolidation. La version produit de `pyproject.toml` et la
version du socle inscrite dans son verrou et son manifeste valent `0.1.2`.
Le template candidat affiche aussi `0.1.2`. Les révisions et les fichiers
restent distincts. Les revues REV-001 à REV-005 décrivent les preuves
historiques par périmètre. Leur statut documentaire `implemented` indique
qu’un rapport existe. REV-001 rapporte une revue indépendante du candidat
initial 0.1.0. L’audit indépendant global du candidat de clôture, son
contre-audit et l’accord humain restent à obtenir.
[Historique et SHA](../../CHANGELOG.md)

Les cibles déclarées à la racine concernent Docker pour le développement,
la CI et la production. Codex est associé au développement. La publication
est désactivée. Au point de départ, le dépôt suivait DES-001 et les décisions
DEC-001 à DEC-005. Aucun document DISC ni fichier de tâches OpenSpec n’était
suivi. Le contrôle `audit status` au SHA indiqué rapporte zéro audit structuré
disponible pour `0.1.2` et aucun accord humain.

Les commits `f024c2e`, `44b023a` et `89ca474` jalonnent respectivement le
socle initial, la stabilisation Git et release, puis le réseau documentaire.
Les trois entrées attendues sont couvertes au point de départ. Git ne détecte
aucune transition historique du numéro de version produit sur cette chaîne.
Les sections 0.1.0 et 0.1.1 du changelog sont des notes éditoriales d’archive.

Depuis ce point de départ, le chantier des fondations adaptatives a intégré
les trois validateurs obligatoires et les contrats des Skills, workflows,
profils et modèles. REV-006 consigne les preuves du candidat correspondant.

## Gestion des versions

Le changement OpenSpec release-management suit les contrôles SemVer,
les preuves de release et la conversion du journal existant. L'association
est rattachée au jalon v0-1. GUIDE-010 décrit les commandes et les données.
L'audit indépendant de clôture et l'accord humain restent à obtenir.

## Capacités constatées au point de départ

| Domaine | Implémentation et preuves | Écart de clôture |
| --- | --- | --- |
| Socle, CLI et contrats | `init`, `status`, `setup`, `doctor`, `validate`, `update`, `lock`, SDK, registres, configuration YAML, schémas et cibles. Les tests couvrent contrats, verrou, chemins, plateformes, configuration et opérations CLI. DEC-001, ARC-001, REF-001 et REV-001. | Rejouer la matrice de clôture avec preuves par cible. |
| Copier et auto-hébergement | Isolation par politique de distribution, référence Git, propriété, `--plan`, sauvegarde par HEAD et préservation des fichiers partagés. Les tests génèrent un enfant, simulent une rupture du socle et exercent l’actualisation avec préservation, selon REV-002, REV-004 et REV-005. | Rejouer la roue et les parcours de mise à jour sur un candidat exact. À la racine, la CLI Codex ne trouve ni la Skill documentaire ni les instructions d’exécution distribuées. L’écart inclut le catalogue d’événements et les contributions documentaires. |
| Markdownlint | Seul module installable du catalogue, version de l’outil verrouillée à `0.24.2`. Le projet l’active en mode partagé. Il existe des tests de configuration, d’installation, de diagnostic et des preuves historiques npm et Docker. | Le registre par défaut de la session indique une installation et une configuration absentes. Vérifier un registre opérationnel sur les cibles retenues et le partage entre projets. |
| Documentation | Les sept types métier et les statuts existants ont des schémas. Le moteur résout les ID, produit les tags Markdown, les relations et l’index JSON, expose `find`, `search`, `relations`, `backlinks`, `graph`, `context` et la synchronisation complète ou `--changed`. Tests de doublons, liens générés, cache, rendu Copier et préservation des zones manuelles. DEC-004, GUIDE-005 et REV-005. | Les relations inverses sont calculées par défaut, leur rendu Markdown est facultatif. Le contrôle général des liens manuels ou distants relève d’un chantier distinct. Vérifier les reprises, la portabilité et la CI du candidat. |
| Skills, agents et IDE | La Skill documentaire existe dans le template. La CLI sait sélectionner les instructions sur un projet dont l’agent est activé. Les tests et REV-005 couvrent la distribution et la sélection pour les deux déclarations. Les contributions JSONC ont des tests de fusion. | Codex est actif à la racine et Hermes désactivé. Le chargement interactif dans les deux agents, les tâches VS Code et la génération Copilot connectée restent à prouver. Le catalogue de Skills, les profils génériques et le lancement sont à concevoir. |
| Gitmoji et changelog | Catalogue, types et scopes multiples, hook optionnel, CI, contexte VS Code, couverture de premier parent et exemption de rattrapage. `changelog status`, `prompt`, `review-prompt` et `validate` sont disponibles. Les tests couvrent merges classiques, squash et rebase, catégories, SHA et références locales. DEC-003, REV-003 et REV-004. | Vérifier sur GitHub le contrôle après push et les artefacts. La CI peut avertir selon la politique. La préparation de release bloque sur une couverture incomplète. Le texte éditorial et la pertinence des références restent à relire. |
| Version et audits | `audit status`, `validate`, `prompt`, `correction-prompt` et `release status`, `plan`, `check`, `prompt`. La CLI distingue produit et socle, détecte les transitions historiques, contrôle le séparateur, le résumé et les rapports REV. Les tests exercent SHA, P0/P1, P2, obsolescence et rattachement du contre-audit. DEC-003 et REV-004. | Les tests des contrôles et les rapports locaux précèdent l’audit indépendant du candidat. L’identité du réviseur, les preuves, les arbitrages et l’accord demandent une décision humaine. |
| OpenSpec et tâches | Trois spécifications suivies. Certaines validations strictes ont utilisé une CLI OpenSpec locale ou jetable. | Aucun changement ni fichier de tâches OpenSpec suivi, aucun module OpenSpec dans la CLI DevBlueprint. L’installation, le cycle de changement et la traçabilité intégrés restent proposés pour la V0.2. |
| Docker et événements | Plans, prompts, build et test Docker existent. Le catalogue et `event list`/`event simulate` inspectent les politiques. REV-001 et REV-004 consignent des preuves Docker antérieures. | Refaire les essais Docker et Linux sur le candidat. Les déclencheurs et revues automatisées relèvent de la V0.4. Les vérifications natives Windows restent séparées. |

Les tests du dépôt incluent des cibles locales et des scénarios optionnels
réels npm et Docker. La configuration CI déclare Windows et Linux sur Python
3.11 à 3.14 ainsi qu’un job Docker. La présence des workflows et leur contrôle
statique attestent leur configuration. Les validations de bout en bout doivent
citer une exécution et la révision associée.
[Tests du produit](../../code/tests) · [CI](../../.github/workflows/ci.yml)

## Travaux de clôture dans l’ordre recommandé

Les intitulés ci-dessous sont des périmètres de travail. Réutiliser les
exigences couvertes par les trois spécifications. Créer un changement et
des tâches OpenSpec seulement pour un écart confirmé et approuvé, puis les
lier à la preuve et au jalon `v0-1`.

| Ordre et priorité | Reste à faire et preuve attendue | Traçabilité et traitement |
| --- | --- | --- |
| 1. Indispensable | Identifier le candidat par SHA, version et roue. Rejouer bootstrap secouru, génération d’un enfant, mise à jour d’un projet test déjà personnalisé, puis auto-hébergement depuis la révision approuvée. Vérifier propriétaire, droits, intégrité, chemins et absence de fichiers internes distribués. Appliquer l’adoption du socle racine explicitement et vérifier son diff. | Exigences et scénarios existants d’[auto-hébergement](../roadmap/archive/PROJECT-legacy-spec-01f23ee578c06b2f.md), DEC-002, GUIDE-002 et REV-002. Ajouter une tâche de clôture sur l’adoption et la preuve de coexistence du socle et du candidat. |
| 2. Indispensable | Vérifier contrats documentaires, identifiants, archives, tags, relations et backlinks, idempotence, incrémental et préservation des zones manuelles. Rejouer chemins et reprise après interruption. Consigner les limites des liens manuels. | Exigences existantes du [réseau documentaire](../roadmap/archive/PROJECT-legacy-spec-b83137699a8230e2.md), DEC-004 et REV-005. Ajouter des scénarios de reprise et portabilité si un écart est confirmé. |
| 3. Important | Vérifier la taille et le rôle de `AGENTS.md`, le chargement réel de la Skill et de ses références dans Codex et Hermes et les tâches documentaires VS Code. Proposer le contrat minimal de sélection, compatibilité et contribution, et choisir les premières Skills justifiées par la CLI. | DEC-005, REV-005 et DES-002. Sujet OpenSpec à proposer pour le contrat minimal et les critères de test de session. Les profils complets dépendent de la V0.3. |
| 4. Indispensable | Rejouer Gitmoji, hooks, historique et couverture du changelog avec un dépôt existant de test. Vérifier SHA, références, rattrapage, transition de version et contrôles audit/release. Vérifier les workflows GitHub et le retour Copilot en IDE. | Exigences du [standard Git](../roadmap/archive/PROJECT-legacy-spec-d6a1b67dd61ec8a4.md), DEC-003, GUIDE-004 et REV-004. Ajouter les vérifications d’adoption et d’exécution distante aux preuves de clôture. |
| 5. Indispensable | Exécuter la matrice de validation du candidat. Conserver par révision les preuves Windows natives, Linux, Docker, npm, roue, tests, CLI, Markdownlint, documentation et sécurité. | Réutiliser les suites et la CI existantes. Proposer une tâche de collecte des preuves et de documentation de chaque limitation. |
| 6. Bloquant | Faire réaliser l’audit global par un contexte indépendant. Inspecter code, contrats, documentation, distribution, Skills, sécurité, modules, tests, changelog et preuves externes. Corriger P0/P1, arbitrer P2, documenter les reports, obtenir le contre-audit et présenter les preuves pour validation humaine. | REV-004 et REV-005 décrivent les axes d’audit. Les futurs rapports REV doivent porter la preuve du candidat et les relations de contre-audit. Le contrôle de release et l’accord précèdent le changement de version et l’engagement de la V0.2. |

Les étapes 2 à 4 peuvent préparer leurs scénarios pendant l’identification
du candidat. Le dossier d’audit dépend des résultats des étapes 1 à 5. Les
données privées, configurations d’agents et secrets restent hors des preuves
partagées. La validation d’un outil externe doit préciser sa version et sa
cible.

## Écarts avec la roadmap précédente et arbitrages

| Sujet | Placement ou résolution proposée |
| --- | --- |
| Standard Git, réseau documentaire, audit de clôture | Conservés en V0.1. Remplacer les intentions désormais implémentées par leurs preuves et leurs vérifications restantes. |
| Projets existants et pilotes métier | Conserver un projet existant de test en V0.1. Placer les migrations autorisées de Resolver puis HexGameGodot en V0.6, après les garanties V0.5. |
| OpenSpec et tâches | OpenSpec est requis en V0.1. Ses spécifications et changements portent les exigences et les tâches. Le module réutilise la CLI et les Skills officielles. |
| Skills et profils | Les contrats, la sélection locale, la composition et les modes sont inclus en V0.1. Le chargement interactif et le lancement avancé de sessions restent des objectifs V0.3. |
| Autres modules et liens | Markdownlint et Lychee sont requis en V0.1. Graphify, Obsidian, RTK et ccusage restent planifiés en V0.2. |
| Événements, Elephant Goldfish et audits | Assurer l’audit V0.1 via un réviseur indépendant autorisé. Réutiliser le catalogue et réserver l’exécution de workflows et l’intégration produit Elephant Goldfish à la V0.4. L’adaptateur Hermes demande une conception et une preuve. |
| Docker et migrations | Garder les fondations déjà disponibles en V0.1. Reporter le renforcement des recettes, la sécurité, les reprises et les migrations plus générales à la V0.5. |
| Changelog après push | Appliquer le contrat de premier parent et l’exemption ciblée de DEC-003. Une exigence de couverture de tous les commits internes à un merge, ou d’un blocage systématique après push, demanderait une nouvelle décision. |
| Sources et arborescence | Garder `pyproject.toml`, `copier.yml` et `distribution.yml` à la racine conformément à DEC-002. Les migrations mécaniques actuelles sont dans le package. La proposition d’un dossier dédié attend un besoin validé. |
| Contexte, Studio et centralisation | Garder navigation bornée et mesure des sorties dans les chantiers du cœur. Réserver Studio, API/MCP, marketplace, AI-Control-Center et recherche avancée aux études après V1.0. Angular et la base centralisée restent des options. L’orchestration généraliste et la gestion des conversations Hermes restent reportées. |
| Nouveaux jalons de consolidation | Ajouter des portes de passage explicites, notamment les pilotes V0.6 et la stabilité V1.0. Le contenu de V0.7 à V0.9 dépend des écarts observés. |

Les arbitrages humains prioritaires portent sur le périmètre du contrat
minimal Skills/profils, le candidat et la méthode d’adoption du socle, les
cibles et accès de validation externe, puis l’ordre et les limites des modules
V0.2. Les décisions et rapports historiques restent référencés avec leur
périmètre d’origine.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=c8125c92ee38aeb30bf29313ff6afc0de8ebcb96a79d1d842a5c0cbc0d27e15a -->

## Tags

- [automation](../tags/automation.md)
- [documentation](../tags/documentation.md)
- [git](../tags/git.md)
- [changelog](../tags/changelog.md)
- [release](../tags/release.md)
- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=ae8744d09475f32b8d7ad5e40279858460356a39c21d3fcaf35ce9b59be63bec -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [contracts](contracts.md) |
| Associé à | [self-hosting — decisions](../decisions/self-hosting.md) |
| Associé à | [git-standard — decisions](../decisions/git-standard.md) |
| Associé à | [documentation — decisions](../decisions/documentation.md) |
| Associé à | [deterministic-automation](../decisions/deterministic-automation.md) |
| Associé à | [bootstrap](../guides/bootstrap.md) |
| Associé à | [git-standard — guides](../guides/git-standard.md) |
| Associé à | [documentation — guides](../guides/documentation.md) |
| Associé à | [validation](../reviews/validation.md) |
| Associé à | [self-hosting — reviews](../reviews/self-hosting.md) |
| Associé à | [git-standard — reviews](../reviews/git-standard.md) |
| Associé à | [git-standard-stabilization](../reviews/git-standard-stabilization.md) |
| Associé à | [documentation-network](../reviews/documentation-network.md) |
| Associé à | [REV-006-validation-des-fondations-adaptatives-v0-1](../reviews/REV-006-validation-des-fondations-adaptatives-v0-1.md) |
| Associé à | [REV-007-espaces-developpement-distants](../reviews/REV-007-espaces-developpement-distants.md) |

<!-- blueprint:relations:end -->
