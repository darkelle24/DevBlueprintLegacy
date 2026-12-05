---
schema_version: 1
id: ARC-001
type: architecture
title: Architecture de DevBlueprint V0.1
status: implemented
summary: Responsabilités du package Python et du dépôt enfant.
tags: []
relations:
  - type: implements
    target: DEC-001
  - type: implements
    target: DEC-002
  - type: implements
    target: DEC-005
  - {type: implements, target: DEC-006}
  - {type: implements, target: DEC-007}
  - {type: implements, target: DEC-008}
  - {type: implements, target: DEC-009}
---

# Architecture de DevBlueprint V0.1

Le package rassemble les contrats JSON Schema, la CLI, le SDK, les adaptateurs
Docker et documentaires et le moteur de distribution. Le fichier `project.yml`
décrit le projet et `blueprint.lock.yml` verrouille ses outils. Le catalogue
distribué décrit leurs capacités. Le registre local inventorie les installations
effectives par clone. Le projet garde son code, ses documents et sa configuration.

## Dépôt auto-hébergé

Le dépôt principal suit le contrat `project.yml` comme tout projet enfant.
`.blueprint/`, `.copier-answers.yml` et `blueprint.lock.yml` constituent
le socle installé et consommé par le dépôt. `docs/`,
`config/` et `docker/` contiennent ses propres documents, spécifications,
paramètres et recettes. Le catalogue applicable au développement et à la CI
verrouille Markdownlint et Lychee.

`code/src/` contient le package Python, le SDK, la CLI et les migrations
mécaniques. Les tests et outils internes résident sous `code/tests/` et
`code/development/`. Les instructions spécifiques au produit commencent
dans `code/AGENTS.md`. Le package candidat est construit depuis ces
sources et son template, même si l'installation racine est indisponible.

`pyproject.toml`, `copier.yml` et `distribution.yml` restent à la racine,
comme prévu dans DEC-002. `artifacts/` reçoit les rapports et index dérivés.
`.local/` reçoit les données de travail locales générées. La politique de
distribution limite l'enfant aux ressources autorisées de `code/template/`.
Le code interne, la roadmap, les audits, les tâches, les tests et les
instructions de développement du produit restent propres au dépôt principal.

## Distribution et évolution

La roue inclut le template et sa politique de distribution. En développement,
l'opérateur peut aussi désigner un checkout local approuvé et une révision
Git, résolue en commit. Copier rend le sous-dossier `code/template/` dans une
zone temporaire, avec des directives limitées et des tâches désactivées.
Les anciens commits déclarant `template/` restent compatibles. L'archive ne
sélectionne que le sous-dossier du template, avec la configuration et la
politique à la racine. Le package
valide les chemins, le texte UTF-8, les fichiers autorisés ou obligatoires de la
source, le manifeste, le catalogue et le verrou.

`.copier-answers.yml` conserve les réponses d'origine et la révision.
`.blueprint/base.json` fixe la version, la révision et les empreintes SHA-256
des fichiers gérés ou partagés, avec fins de ligne normalisées. La mise à jour
exige un arbre Git propre et référence le `HEAD` existant comme sauvegarde.
Elle agrège les divergences de contenu et traite un chemin invalide comme une
erreur bloquante. Un fichier partagé modifié bloque l'application si le rendu
cible a également changé, sauf préservation explicite. Les chemins inconnus
et les fichiers du projet sont conservés.

Avant l'application, la CLI reprend le verrou du projet, revérifie Git et les
octets concernés, puis écrit chaque fichier atomiquement. En cas d'erreur
interceptée, elle restaure les écritures déjà réalisées. Git reste le point
de restauration après une interruption brutale. Le manifeste et la version
restent gérés. Les entrées actives du verrou doivent rester identiques et les
actifs correspondants sont vérifiés par rapport au package.

L'auto-mise à jour utilise ce même parcours. Le dossier `code/` est sous
propriété du projet, y compris le template candidat. La CI génère et met à jour
des projets temporaires. Pour la procédure de récupération et la mise à jour
manuelle, voir le [guide de bootstrap](../guides/bootstrap.md).

## Installation et intégrations

Le SDK résout et valide les paramètres, verrouille le registre et coordonne les
opérations. Le code Python d'installation provient du package de confiance.
Les adaptateurs V0.1 partagent le verrou, la configuration et le registre.
Markdownlint utilise npm et des verrous de dépendances.
Lychee utilise une archive officielle vérifiée par SHA-256. Le catalogue
déclare les modules requis par usage et les outils planifiés. Les permissions
du module décrivent ses besoins. Le diagnostic exécute les outils verrouillés.

L'installation en mode Docker construit la recette approuvée depuis le package
et sépare les installations par moteur Linux et architecture. Le projet peut
construire explicitement son propre Dockerfile depuis le contexte qu'il a déclaré.
La commande vérifie le périmètre du contexte et la présence d'un `.dockerignore`.
Son test exécute le conteneur en lecture seule, avec réseau désactivé et sans
capacités supplémentaires. Le contrôle de la recette applicative et des données
du contexte relève du projet. La publication GHCR suit son propre workflow
d'activation et de permissions.

Le standard Git prolonge le cœur sans module ni compte d'IA. Le validateur
des commits et celui du changelog partagent le catalogue et les règles de
qualification. Le changelog compare les entrées à la chaîne de premier
parent de la branche examinée. Le journal continu adopte le numéro déclaré
à ce SHA. Une consolidation lit les parents Git et garde dans le même
registre les entrées originales et les associations par ligne. Le journal
affiche l’entrée consolidée ; le registre de release conserve séparément
les intervalles publiés vérifiés par rapport aux tags et les déploiements.
Les prompts transmettent des SHA et des commandes d'inspection à Codex
ou Hermes. Les agents utilisent les preuves du projet pour leurs analyses.

Les contrôles de release combinent couverture, état Git, sources de
version, politique et rapports d'audit du projet. Le schéma de document
porte l'identité et les relations REV. Une extension validée porte l'état
audité et les anomalies. La vérification finale rattache le commit dédié
de version et ses sources synchronisées au candidat inspecté. La CLI
présente les conditions bloquantes et les attestations de l'opérateur.
[Guide Git](../guides/git-standard.md)

Les automatisations réutilisables sont des fonctions Python exposées par
la CLI ou le SDK. Les agents choisissent les preuves, interprètent les
résultats et rédigent les décisions selon [DEC-005](../decisions/deterministic-automation.md).

## Espaces de développement à distance

Le module optionnel remote-workspace distribue les actifs de son conteneur et
génère les réglages MCP sur le poste. Il utilise le plan Docker de développement,
un volume de projet dédié et un lanceur SSH borné sur l'hôte. Le client conserve
sa connexion au fournisseur IA. La recette isole le processus distant, et
l'opérateur contrôle les transferts réseau externes et l'administration Docker.
[Design et critères de qualification](../design/DES-003-espaces-developpement-distants.md)

## Réseau documentaire

`documentation.py` partage le lecteur YAML, les types et la résolution
d'identifiants avec la validation historique. `doc_network.py` calcule
les relations inverses et les appartenances aux tags. Les requêtes lisent
les en-têtes et limitent les résultats. `doc_sections.py` génère les
liens relatifs et vérifie l'empreinte des zones Markdown avant écriture.
La synchronisation emprunte le verrou du projet. Le mode incrémental
compare une empreinte du fichier et des sections attendues, calculées sur
le graphe courant. Les contrôles en lecture seule revérifient tous les
blocs Markdown.

Le périmètre se limite au chemin documentaire déclaré. Les dossiers
cachés, caches, environnements et dossiers de sortie usuels sont exclus.
Les autres Markdown avec métadonnées sont indexés, y compris sous
`archive/`. Le statut `archived` signale aussi un document archivé.
`tags/` est réservé aux fiches thématiques. Les sources Copier, le socle
installé et les artefacts restent hors de ce périmètre.
Les liens et les JSON dérivent du front matter. Copier distribue les
schémas, le modèle, les instructions et les intégrations. Les fiches et
documents appartiennent au projet.
[Guide du réseau documentaire](../guides/documentation.md)

La maintenance de chemins est distincte du réseau d’identifiants. Le moteur
normalise le diff du worktree, la comparaison d’un commit avec un parent et
les opérations explicites en correspondances de chemins. Il sélectionne les
fichiers candidats lors d’un seul parcours, vérifie les destinations puis
applique les corrections sous le verrou du projet. Le hook lit l’index que
Git lui fournit, y compris pour un commit partiel. L’historique ancien n’est
consulté qu’en maintenance globale ou sur demande explicite.

Le changelog continu projette les générations depuis le même registre et les
versions déclarées sur la chaîne de premier parent. Les archives et leur index
ne constituent ni un registre parallèle ni une preuve de publication.
Le moteur commun recalcule les liens Markdown lors du déplacement.

## Skills distribuées

Copier distribue les Skills communes et leurs métadonnées. Le catalogue
valide les chemins, dépendances, compatibilités et références. Les workflows
déclarent les Skills de départ, celles des étapes et les validations
attendues. La planification conserve la tâche dans une session généraliste.

Les profils précisent le périmètre, les références, les itérations et les
permissions souhaitées. Un modèle identifié possède une déclaration de
capacités distincte. Le plan résout les modes autonomous, guided et constrained
avec des données locales. Le contexte contient des références bornées issues
du réseau documentaire. L’application des restrictions et l’exécution des
étapes relèvent du runtime et de l’opérateur.
[OpenAI](https://developers.openai.com/api/reference/cli)
[Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=f2d98428b32046a18eb0386e140c600d429410849328926f84cca23dd1d66b2e -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Implémente | [decisions](../decisions/decisions.md) |
| Implémente | [self-hosting — decisions](../decisions/self-hosting.md) |
| Implémente | [deterministic-automation](../decisions/deterministic-automation.md) |
| Implémente | [DEC-006-skills-first](../decisions/DEC-006-skills-first.md) |
| Implémente | [DEC-007-reuse-first](../decisions/DEC-007-reuse-first.md) |
| Implémente | [DEC-008-generalist-first](../decisions/DEC-008-generalist-first.md) |
| Implémente | [DEC-009-capability-adaptive](../decisions/DEC-009-capability-adaptive.md) |

<!-- blueprint:relations:end -->
