---
schema_version: 1
id: DES-002
type: design
title: Architecture cible des extensions
status: proposed
summary: Contrats proposés pour les modules, les agents, les workflows et la maintenance.
tags: [automation, ai-agents, documentation]
relations:
  - {type: depends_on, target: ARC-001}
  - {type: depends_on, target: DEC-002}
  - {type: depends_on, target: DEC-004}
  - {type: depends_on, target: DEC-005}
  - {type: relates_to, target: REF-001}
created_on: '2026-11-30'
---

# Architecture cible des extensions

Ce design propose des extensions à ARC-001. Les contrats installés restent
ceux de REF-001. Les changements de schéma et les compatibilités demandent
des preuves et une décision avant d’entrer dans une spécification.

## Modules et état effectif

Le catalogue distribuable peut contenir l’ensemble des modules approuvés.
Le projet choisit quels modules sont configurés, installés et visibles pour
ses agents. Le verrou, le SDK et le registre partagés restent les services de
base. Chaque module annonce versions, dépendances, plateformes, permissions
et capacités. Le diagnostic distingue disponibilité, activation, installation,
configuration, compatibilité et bon fonctionnement. Le retrait partagé tient
compte des autres projets qui utilisent encore l’outil.

Selon le besoin et le contrat retenu, un module fournit `module.yml`, des
opérations Python (`install.py`, `configure.py`, `update.py`, `uninstall.py`,
`doctor.py`), `instructions.md`, une recette `Dockerfile`, ainsi que des
`skills/`, `prompts/` ou `templates/`. Les responsabilités et points
d’extension restent à valider. L’adaptateur Markdownlint actuel est enregistré
dans le SDK et le manifeste reste soumis au contrat de la V0.1.

| Candidat | Preuve attendue pour l’intégration |
| --- | --- |
| OpenSpec | Installation verrouillée, configuration, cibles d’agents et Skills, recette Docker selon la cible, spécifications, changements, tâches, découpage utile des tâches, archivage, validation et liens documentaires. Réutiliser les fonctions OpenSpec. |
| Graphify | Index de code et navigation des dépendances sur un projet, mise à jour du graphe et accès depuis les agents. Exploiter les relations documentaires si un format compatible est vérifié. |
| Obsidian | Vault facultatif, liens Markdown, graphe, tags, backlinks, relations et tableaux de bord. Les documents restent utilisables sans Obsidian. Les plugins sont optionnels. |
| Lychee | Vérification des liens manuels et distants, exclusions, résultats exploitables localement et en CI. La résolution structurée par ID reste au moteur documentaire. |
| RTK | Réduction mesurée des sorties sur un corpus, compatibilité des commandes et agents, conservation des diagnostics nécessaires, désactivation vérifiée. |
| ccusage | Collecte limitée aux formats compatibles, résumé des usages, distinction entre mesure et estimation, protection des données locales. |

OpenSpec et Lychee sont intégrés aux fondations V0.1. REV-006 porte les
preuves du candidat. La V0.2 peut comparer les coûts et la
compatibilité des autres candidats sur un
enfant représentatif. Les adaptateurs d’agents deviennent des candidats au
contrat de la V0.3 après validation des contributions modulaires.

## Skills, profils et adaptateurs

Proposer en V0.1 un contrat minimal de chargement progressif, avec Skill
obligatoire, à la demande ou désactivée. Définir l’origine, la compatibilité,
la priorité entre contributions du socle, du projet et des modules, et le
comportement en cas de conflit. Le socle fournit d’abord les Skills liées aux
capacités disponibles. Après la Skill documentaire, les candidats sont
`blueprint-context`, `blueprint-execution`, `blueprint-git`,
`blueprint-changelog`, `blueprint-audit`, `blueprint-release`,
`blueprint-testing` et `blueprint-modules`, ainsi que les références Docker et
migration. Une Skill `blueprint-openspec` dépend d’un parcours OpenSpec
opérationnel.

En V0.3, un profil pourra définir rôle, objectifs, contraintes, Skills,
modules compatibles, préparation, validations finales et autorisations.
Les préférences de modèle dépendent de l’adaptateur. Les profils envisagés
sont Generalist, Developer, Bugfix, Architect, Documentalist, Auditor,
Release Manager, DevOps et Project Manager. Un projet pourra partir d’un
généraliste, choisir un profil explicite ou résoudre celui d’une tâche
structurée. La sélection sera reproductible à configuration égale.

La famille envisagée comprend `skill list`, `skill show`, `skill validate`,
`agent list`, `agent show`, `agent plan`, `agent doctor` et `agent launch`.
La commande actuelle est `agent instructions`. Prévoir la sélection du profil
depuis VS Code. Le lancement dépend des capacités et autorisations de chaque
agent. Réutiliser la session principale lorsqu’elle suffit. Le profil décrit
la configuration, une session ou un sous-agent exécute le travail, un agent
externe utilise son propre adaptateur et une délégation confie une tâche
bornée. Un test de session par agent vérifie les capacités et les diagnostics
d’incompatibilité.

## Événements et revues

Réutiliser le catalogue existant et ses identifiants. Il couvre déjà les
événements de design, architecture, spécification, tâche, implémentation,
tests, documentation, migration, Docker et release, ainsi que les événements
Git, changelog et audit de DEC-003. Le template candidat ajoute les événements
de création, mise à jour, synchronisation et validation documentaires.
`event list` et `event simulate` inspectent les déclarations actuelles.
L’exécution reste un chantier de la V0.4. [Catalogue candidat](../../code/template/.blueprint/events/catalog.yml)

Chaque projet règle les réactions déclarées par ses modules et leurs modes
`disabled`, `manual`, `recommended` ou `required`. Les conditions proposées
portent sur le type de tâche, les chemins modifiés, l’agent, le module,
la complexité, le risque, l’environnement et le profil. Les contrôles
déterministes restent exécutables sans IA. Les appels IA demandent une
autorisation, une politique de consommation, un plafond de délégations et de
concurrence, des résultats structurés, des traces, des preuves et une gestion
des échecs.

Elephant Goldfish est candidat aux revues de design, architecture,
spécification, implémentation, tests, documentation, sécurité et release.
Évaluer l’intégration Codex et concevoir puis éprouver l’adaptateur Hermes.
Une revue indépendante utilise un contexte distinct et identifie le réviseur,
le périmètre, la révision et les preuves. Une auto-relecture peut fournir des
constats de préparation. Les workflows restent bornés aux contrôles du projet.
La gestion des conversations Hermes et l’orchestration multi-IA généraliste
restent hors du périmètre produit courant.

## Industrialisation, migrations et Docker

Étendre les capacités existantes de verrouillage, préservation, simulation et
diagnostic avec des preuves de compatibilité entre contrats et versions,
détection de dérive, sauvegarde, réparation et reprise. Python analyse les
entrées, simule et applique les transformations mécaniques. Les adaptations
sémantiques passent par un agent ou un humain. Chaque migration indique les
fichiers concernés, les divergences, le point de récupération et le résultat
de validation. Éprouver les scénarios de conflit, d’interruption et de reprise.

Assembler les dépendances Docker par recettes approuvées et scripts
réutilisables. Le projet possède la recette finale. Vérifier build, sécurité,
reproductibilité et tests des cibles de développement, CI, production et
Dev Containers. Garder les secrets et identifiants IA hors des images. La
publication facultative via GitHub Packages ou GHCR demande son activation
et ses permissions. Le test Linux en conteneur et le test Windows natif
fournissent des preuves distinctes.

## Études après V1.0

- **DevBlueprint Studio.** Inventaire des projets, versions et modules,
  navigation par graphe, tags, documents, roadmap, tâches, changelog, audits
  et résultats de validation. Étudier diagnostic, comparaison, migrations,
  profils et lancement d’outils. Réutiliser les services Python. Comparer les
  options d’interface et de stockage avant de choisir Angular ou une base
  centralisée.
- **API et MCP.** Exposer les services déterministes de recherche, relations,
  contexte, tâches, validation, diagnostic et consultation de rapports. Définir
  des droits par projet, ressource et commande, avec un périmètre explicite.
- **Catalogue tiers.** Étudier la distribution versionnée, la provenance,
  l’intégrité, les dépendances, permissions et compatibilités, le cycle
  d’installation, de mise à jour, de désactivation et de désinstallation.
  Conditionner l’adoption à une étude de confiance et de sécurité.
- **AI-Control-Center.** Garder le projet indépendant. DevBlueprint pourrait
  fournir identité, profils, Skills, tâches, contexte, rapports, événements
  et données d’exécution. AI-Control-Center pourrait gérer fournisseurs,
  clés, files, concurrence, consommation, sessions, modèles, suivi et
  autorisations. Une centralisation dans DevBlueprint exigerait sa propre
  décision d’architecture.
- **Recherche et contexte.** Examiner embeddings, RAG, recherche sémantique,
  analyse d’impact, contexte adaptatif, graphes interprojets et sélection
  avancée de connaissances après stabilisation du moteur déterministe. Prouver
  les gains de contexte, de temps ou de qualité sur des usages représentatifs.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=d5b55387cd8dad3e4abac38d8b371a8e61c00740dd72a6e62168aa9fa0c0d26a -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)
- [documentation](../tags/documentation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=6a3a81282156312d3070140efb79f9206eeca2cb392aa16a15b2ca71dce6f80f -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Dépend de | [architecture](../architecture/architecture.md) |
| Dépend de | [self-hosting — decisions](../decisions/self-hosting.md) |
| Dépend de | [documentation — decisions](../decisions/documentation.md) |
| Dépend de | [deterministic-automation](../decisions/deterministic-automation.md) |
| Associé à | [contracts](../reference/contracts.md) |

<!-- blueprint:relations:end -->
