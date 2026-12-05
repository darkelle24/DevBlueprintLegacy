---
status: draft
tags: []
relations: []
schema_version: 1
id: PRM-E7E88963A4BE2539E34FEDBB66D983567E1FF3ACE7B47006761EF2A9BA6D9882
type: prompt
owner: PROJECT
title: Normalisation documentaire, maintenance automatique et orchestration des sessions de commit
summary: Normalisation documentaire, maintenance automatique et orchestration des sessions de commit
created_on: '2026-12-05'
sequence: 3
prompt_role: original
source_sha256: 56b4169e1d72d409e4e6c00aa685bb5f7ed42f6b8dbf7a235f6cd064728c227e
origin: user
scopes:
- M001-F006
- M001-F009
- M004-F010
- M005-F007
---

# DevBlueprint — Normalisation documentaire, maintenance automatique et orchestration des sessions de commit

# PARTIE A — OBJECTIFS ET PRINCIPES GÉNÉRAUX

## 1. Objectifs

Faire évoluer les systèmes existants de DevBlueprint afin de :

- Rendre les dossiers de la roadmap immédiatement compréhensibles.
- Ajouter des descriptions courtes aux dossiers M et F.
- Normaliser les noms des fichiers documentaires.
- Corriger définitivement les intitulés des références documentaires générées.
- Supprimer l'affichage inutile des identifiants techniques et SHA dans les références destinées aux humains.
- Mutualiser les mécanismes de formatage des références.
- Maintenir automatiquement les références lors des renommages, déplacements et suppressions de fichiers.
- Intégrer la normalisation des noms au moteur de réparation des liens existant.
- Créer un orchestrateur global de maintenance après commit.
- Introduire un système de sessions de commit.
- Séparer strictement les responsabilités des agents développeurs et des agents chargés des commits.
- Permettre le découpage des modifications en plusieurs commits fonctionnels.
- Générer un commit de changelog distinct pour chaque commit fonctionnel.
- Exécuter une seule maintenance automatique à la fin de chaque session de commit.
- Empêcher toute récursion infinie entre commits, changelog et maintenance.
- Réduire au maximum les appels aux outils et la consommation de tokens des agents IA.
- Conserver la possibilité de revenir facilement en arrière avant un push.

Ce prompt remplace les exigences précédentes relatives à la répartition des responsabilités entre agents et au déclenchement de la maintenance.

Les autres exigences précédemment validées concernant le changelog, la documentation et le moteur de réparation des références restent applicables.

En cas de contradiction, les exigences du présent prompt sont prioritaires.

## 2. Principes fondamentaux

Respecter la philosophie de DevBlueprint :

- Confier au programme toutes les opérations déterministes.
- Réduire le nombre d'appels effectués par les agents IA.
- Ne pas demander aux IA de réaliser manuellement des recherches ou corrections que le programme peut effectuer.
- Réutiliser les composants, registres, schémas, commandes et Skills existants.
- Ne pas créer de systèmes concurrents.
- Éviter la duplication des données déjà disponibles dans Git.
- Préserver les données historiques et les modifications locales.
- Privilégier les traitements incrémentaux lorsque cela est pertinent.
- Mutualiser les opérations lorsqu'elles portent sur plusieurs commits.
- Ne pas introduire de service permanent ou de dépendance lourde sans bénéfice mesurable.
- Ne pas réintroduire OpenSpec.

## 3. Analyse préalable

Avant toute implémentation :

- Analyser les systèmes existants de gestion documentaire, de roadmap, de changelog et de versionnement.
- Identifier les générateurs de références et de relations documentaires.
- Analyser les commandes de réparation déjà disponibles.
- Identifier les mécanismes de création et de consolidation des commits.
- Identifier les mécanismes de couverture du changelog.
- Analyser les Skills et instructions distribuées aux agents.
- Vérifier les contraintes liées aux merges, à Copier, aux projets enfants et aux worktrees.
- Identifier les documents et archives dont le contenu doit être conservé à l'identique.
- Rattacher les développements aux fonctionnalités M/F/ST existantes ou créer les fonctionnalités nécessaires.

Ne pas créer une architecture parallèle lorsqu'un composant existant peut être étendu.

---

# PARTIE B — NORMALISATION DES DOSSIERS DE LA ROADMAP

## 4. Ajouter une description aux dossiers M et F

Les dossiers représentant les jalons et fonctionnalités ne doivent plus être nommés uniquement à partir de leur identifiant.

Ajouter une description courte permettant de comprendre leur contenu directement depuis l'explorateur de fichiers, GitHub, VS Code ou Obsidian.

### Jalons

Format :

```text
MXXX-description-courte
```

Exemples indicatifs :

```text
M001-socle-initial
M002-moteur-universel-de-tests
M003-orchestration-des-agents
M004-outillage-et-automatisation
M005-cycle-de-developpement-natif
```

Pour un jalon M, la description doit représenter le changement principal, l'objectif majeur ou l'évolution centrale apportée par ce jalon.

Elle ne doit pas tenter de résumer l'ensemble des fonctionnalités qu'il contient.

### Fonctionnalités

Format :

```text
FXXX-description-courte
```

Exemples indicatifs :

```text
F005-gestion-des-releases
F006-standard-git
F007-workspace-distant
F010-gestion-du-changelog
F011-roadmap-native
F012-retrait-openspec
```

Pour une fonctionnalité F, la description doit représenter son objectif principal.

## 5. Conventions des descriptions

Réutiliser le générateur de noms et de slugs déjà utilisé pour les autres documents DevBlueprint.

Respecter les règles suivantes :

- Identifiant en majuscules.
- Description en minuscules.
- Mots séparés par des tirets.
- Aucun espace.
- Aucun accent.
- Aucun caractère incompatible avec Windows ou Linux.
- Description composée de 10 mots maximum, sans compter l'identifiant M ou F.
- Privilégier les descriptions les plus courtes possible tout en restant compréhensibles.
- Ne pas couper un mot au milieu.
- Éviter les répétitions inutiles.
- Respecter les éventuelles limites de longueur des chemins déjà définies par DevBlueprint.

Ne pas imposer une longueur minimale.

Une description de deux ou trois mots est préférable lorsqu'elle permet déjà de comprendre le contenu.

## 6. Génération automatique des descriptions

Lors de la création d'un jalon ou d'une fonctionnalité :

1. Utiliser une description courte déjà fournie si elle existe.
2. Sinon, exploiter le titre et les métadonnées du document correspondant.
3. Appliquer le générateur de slugs existant.
4. Respecter la limite de 10 mots.
5. Vérifier la validité et l'unicité du nom obtenu.

Ne pas demander systématiquement à l'IA de fournir un nom de dossier supplémentaire si le programme peut le dériver du titre.

Si aucune description pertinente ne peut être déterminée automatiquement, signaler uniquement le nom manquant.

Ne pas inventer arbitrairement une description sans rapport avec le contenu du jalon ou de la fonctionnalité.

## 7. Structure cible de la roadmap

Exemple indicatif :

```text
docs/
└── roadmap/
    ├── M001-socle-initial/
    │   ├── M001.md
    │   ├── F005-gestion-des-releases/
    │   │   ├── M001-F005.md
    │   │   ├── prompts/
    │   │   ├── audits/
    │   │   └── tests/
    │   └── F006-standard-git/
    │       ├── M001-F006.md
    │       ├── prompts/
    │       │   ├── M001-F006-P001-standard-git.md
    │       │   └── M001-F006-P002-reference.md
    │       ├── audits/
    │       └── tests/
    │
    └── M004-outillage-et-automatisation/
        ├── M004.md
        └── F010-gestion-du-changelog/
            ├── M004-F010.md
            ├── prompts/
            ├── audits/
            └── tests/
```

Les noms des fichiers principaux des jalons et fonctionnalités peuvent conserver leurs conventions actuelles.

La présente évolution concerne principalement les noms des dossiers M et F.

## 8. Stabilité des identifiants

Les descriptions ajoutées aux dossiers ne doivent jamais devenir les identifiants techniques des jalons ou fonctionnalités.

Par exemple :

```text
M004-outillage-et-automatisation
```

doit toujours être identifié par :

```text
M004
```

Et :

```text
F010-gestion-du-changelog
```

doit toujours être identifié par :

```text
M004-F010
```

dans les contextes nécessitant l'identifiant complet de la fonctionnalité.

Adapter tous les composants qui supposent actuellement que les dossiers se nomment exactement `M004` ou `F010`.

Rechercher les dossiers à partir des identifiants et métadonnées canoniques.

Ne pas dépendre de leur description pour résoudre une fonctionnalité.

Ne pas renommer systématiquement un dossier lorsque son titre évolue légèrement.

---

# PARTIE C — NORMALISATION DES NOMS DE FICHIERS

## 9. Préfixes documentaires en majuscules

Tous les préfixes correspondant à un type documentaire ou à un identifiant reconnu doivent être écrits en majuscules.

### Exemples

| Ancien nom | Nouveau nom |
|---|---|
| des-110-cycle-de-d-veloppement-natif.md | DES-110-cycle-de-d-veloppement-natif.md |
| guide-011-espace-developpement-distant.md | GUIDE-011-espace-developpement-distant.md |
| rev-010-contre-audit.md | REV-010-contre-audit.md |
| dec-005-automatisation.md | DEC-005-automatisation.md |
| arc-001-architecture.md | ARC-001-architecture.md |
| ref-003-gestion-des-versions.md | REF-003-gestion-des-versions.md |
| m001-f006-p002-reference.md | M001-F006-P002-reference.md |
| project-p002-refonte-changelog.md | PROJECT-P002-refonte-changelog.md |

Conserver les descriptions en minuscules.

Ne pas modifier arbitrairement le reste du nom lorsque seule la casse du préfixe est incorrecte.

## 10. Identification des types documentaires

Utiliser les schémas et conventions documentaires existants pour reconnaître les préfixes et identifiants.

Prendre notamment en charge, lorsqu'ils sont définis par DevBlueprint :

- M
- F
- ST
- P
- A
- T
- DES
- ARC
- GUIDE
- REV
- DEC
- REF
- PROJECT

Centraliser les conventions de nommage.

Ne pas multiplier les listes de préfixes codées en dur dans différents modules.

Ne pas renommer les fichiers qui ne possèdent pas de type documentaire reconnu ou dont le nom est volontairement défini par une autre convention.

Exemples de fichiers à préserver :

```text
README.md
CHANGELOG.md
SKILL.md
bootstrap.md
git-standard.md
test_lifecycle.py
config.yml
```

Si le type documentaire ou l'identifiant attendu ne peut pas être déterminé de manière fiable, signaler le problème sans effectuer de renommage arbitraire.

## 11. Compatibilité Windows et Git

Prendre correctement en charge les renommages qui modifient uniquement la casse.

Exemple :

```text
guide-011-espace-developpement-distant.md
→ GUIDE-011-espace-developpement-distant.md
```

Sur les systèmes de fichiers insensibles à la casse, utiliser si nécessaire un chemin temporaire intermédiaire.

Vérifier que Git reconnaît correctement le changement de nom.

Prendre en compte :

- Windows.
- Linux.
- Docker.
- Les worktrees.
- Les collisions de noms.
- Les chemins longs.
- Les caractères Unicode.

Ne pas modifier silencieusement l'index Git.

---

# PARTIE D — CORRECTION GLOBALE DES RÉFÉRENCES DOCUMENTAIRES

## 12. Corriger le générateur des relations documentaires

Un problème persiste actuellement dans les références générées par DevBlueprint.

Exemple de document concerné :

```text
docs/roadmap/M001/F006/prompts/M001-F006-P002-reference.md
```

Ce document contient notamment une relation de ce type :

```markdown
| Relation | Document |
| --- | --- |
| Associé à | [PRM-34314E857D93E50BA5C3DD3DBA64208CC0A52370862168DAC1755CED656DCF5B — Refonte du changelog et maintenance automatique des références](../../../prompts/PROJECT-P002-refonte-du-changelog-et-maintenance-automatique-des-referenc.md) |
```

L'identifiant technique utilisé dans l'intitulé rend la référence inutilement longue.

Le SHA ou l'identifiant technique ne doit pas être utilisé comme intitulé visible de la référence.

### Résultat attendu

```markdown
| Relation | Document |
| --- | --- |
| Associé à | [PROJECT-P002-refonte-du-changelog-et-maintenance-automatique-des-referenc](../../../prompts/PROJECT-P002-refonte-du-changelog-et-maintenance-automatique-des-referenc.md) |
```

Utiliser le véritable nom du fichier cible, sans son extension.

Le chemin relatif devra naturellement être recalculé après la migration des dossiers.

## 13. Auditer l'ensemble des générateurs

Ne pas corriger uniquement le fichier fourni en exemple.

Identifier pourquoi le générateur utilise encore des identifiants techniques dans les intitulés malgré les précédentes exigences.

Auditer notamment les générateurs de :

- Relations documentaires.
- Backlinks.
- Fiches de tags.
- Changelogs.
- Roadmaps.
- Références de prompts.
- Références d'audits.
- Références de tests.
- Références entre documents.
- Index et vues documentaires destinés aux humains.

Rechercher les fonctions qui produisent des intitulés à partir des identifiants documentaires, SHA, empreintes, anciens identifiants, titres documentaires ou noms de fichiers virtuels.

Identifier et corriger la cause réelle du problème dans le programme.

Ne pas se limiter à effectuer un remplacement dans les fichiers Markdown actuellement générés.

## 14. Fonction commune de formatage des références

Créer ou réutiliser une fonction centrale chargée de déterminer l'intitulé des références documentaires générées.

### Règle principale

L'intitulé doit correspondre au véritable nom du fichier cible sans son extension.

| Fichier cible | Intitulé généré |
|---|---|
| M001-F006.md | M001-F006 |
| M001-F006-P002-reference.md | M001-F006-P002-reference |
| GUIDE-011-espace-developpement-distant.md | GUIDE-011-espace-developpement-distant |
| DES-110-cycle-natif.md | DES-110-cycle-natif |
| test_lifecycle.py | test_lifecycle |

Ne pas ajouter automatiquement :

- Un SHA.
- Un identifiant technique supplémentaire.
- L'extension du fichier.
- Le titre complet du document.
- Une description redondante.

En cas d'homonymie, ajouter uniquement les informations nécessaires pour distinguer les fichiers.

Préserver les intitulés personnalisés volontairement rédigés dans le contenu manuel.

Tous les générateurs automatiques doivent utiliser cette même logique.

## 15. Conservation des identifiants techniques

Ne pas supprimer les identifiants techniques nécessaires au fonctionnement interne.

Les conserver notamment dans :

- Les front matters YAML.
- Les registres canoniques.
- Les index JSON.
- Les relations structurées.
- Les marqueurs d'intégrité.
- Les preuves de provenance.
- Les références Git nécessitant un SHA.

Le problème concerne leur affichage inutile dans les intitulés destinés aux humains.

Ne pas modifier arbitrairement les identifiants existants.

Si un véritable nom de fichier historique contient lui-même un identifiant technique, ne pas inventer un nouveau nom sans disposer d'une convention et d'une correspondance fiables.

## 16. Régénération des sections protégées

Les sections documentaires générées peuvent notamment être encadrées par des marqueurs tels que :

```html
<!-- blueprint:generated sha256=... -->

## Relations documentaires

...

<!-- blueprint:relations:end -->
```

Respecter le fonctionnement de ces marqueurs.

Le générateur officiel doit :

1. Vérifier l'intégrité de la section existante.
2. Régénérer son contenu selon les nouvelles conventions.
3. Actualiser les chemins des références.
4. Actualiser leurs intitulés.
5. Recalculer l'empreinte d'intégrité.
6. Préserver le contenu manuel situé en dehors des sections générées.

Ne pas désactiver les vérifications d'intégrité.

Ne pas modifier manuellement les sections générées pour contourner le programme.

Préserver également les prompts originaux, audits et archives dont les octets constituent une preuve historique.

---

# PARTIE E — COMMANDES DE VALIDATION ET DE RÉPARATION DU NOMMAGE

## 17. Commandes CLI

Créer ou étendre une famille de commandes permettant de vérifier et corriger les conventions de nommage.

```bash
blueprint docs naming check
blueprint docs naming check --changed
blueprint docs naming check --commit HEAD

blueprint docs naming repair --changed --apply
blueprint docs naming repair --commit HEAD --apply
blueprint docs naming repair --commit "<SHA>" --apply
blueprint docs naming repair --all --apply
blueprint docs naming repair --all --dry-run
```

Prévoir des sorties structurées avec `--json`.

Ces commandes doivent rester disponibles individuellement pour les utilisateurs, les scripts, les opérations de maintenance et les cas particuliers.

Les agents IA ne doivent cependant pas être obligés de les lancer séparément lors du workflow normal de commit.

## 18. Cas pouvant être réparés automatiquement

| Problème | Action |
|---|---|
| Préfixe documentaire en minuscules | Normaliser la casse |
| Dossier M sans description | Générer une description à partir des métadonnées |
| Dossier F sans description | Générer une description à partir des métadonnées |
| Description dépassant 10 mots | Raccourcir selon les conventions déterministes |
| Espaces dans une description | Appliquer le générateur de slugs |
| Accents dans une description | Appliquer le générateur de slugs |
| Collision de chemins | Signaler sans écraser |
| Identifiant contradictoire | Signaler sans renommer |
| Type documentaire inconnu | Signaler si une convention est attendue |
| Description impossible à déterminer | Demander uniquement la description manquante |

Ne pas réparer automatiquement un nom lorsqu'il existe une ambiguïté concernant l'identité du document.

## 19. Intégration au moteur de réparation des liens

Le moteur de nommage doit transmettre directement les anciens et nouveaux chemins au moteur central de réparation des références.

Ne pas demander à l'IA de lancer une seconde commande après chaque renommage.

Exemple de plan interne :

```json
{
  "operations": [
    {
      "type": "move",
      "from": "docs/roadmap/M001",
      "to": "docs/roadmap/M001-socle-initial"
    },
    {
      "type": "move",
      "from": "docs/guides/guide-011-espace-developpement-distant.md",
      "to": "docs/guides/GUIDE-011-espace-developpement-distant.md"
    }
  ]
}
```

Transmettre ces informations directement en mémoire lorsque cela est possible.

Ne pas créer de registre JSON historique permanent pour stocker ces opérations.

Le moteur doit :

- Résoudre les déplacements imbriqués.
- Mutualiser les recherches.
- Actualiser les références entrantes.
- Recalculer les références sortantes.
- Actualiser les intitulés générés.
- Actualiser les registres et index.
- Régénérer les sections documentaires concernées.
- Vérifier les destinations finales.

Lorsque les chemins sont connus, ne pas consulter inutilement l'historique Git ou le cache SQLite.

---

# PARTIE F — CONSERVATION DU MOTEUR DE RÉPARATION DES RÉFÉRENCES

## 20. Modes de réparation

Conserver tous les modes précédemment définis.

```bash
blueprint docs links check
blueprint docs links check --changed
blueprint docs links check --commit "<SHA>"

blueprint docs links repair --changed --apply
blueprint docs links repair --commit HEAD --apply
blueprint docs links repair --commit "<SHA>" --apply
blueprint docs links repair --all --apply

blueprint docs links repair --move "<old>" "<new>" --apply
blueprint docs links repair --delete "<path>" --apply
blueprint docs links repair --delete "<old>" --replacement "<new>" --apply
blueprint docs links repair --batch "<operations.json>" --apply
```

Conserver également les modes de prévisualisation, de vérification historique approfondie, de consultation de l'historique et de gestion du cache.

Tous les modes doivent réutiliser le même moteur de recherche, résolution, réparation et validation.

## 21. Réparation à partir d'un commit

Le mode `--commit` doit comparer directement le commit sélectionné avec son parent.

Pour un merge, utiliser par défaut le premier parent et permettre une sélection explicite d'un autre parent.

Pour un commit initial, utiliser un état de référence vide.

Rechercher ensuite les références affectées dans les fichiers actuels du projet, et non uniquement dans les fichiers modifiés par le commit.

Ne pas restaurer l'ancien commit.

Ne pas modifier l'historique Git.

Ne pas effectuer d'amend automatique.

Si la destination a de nouveau changé depuis le commit sélectionné, utiliser les métadonnées existantes et les comparaisons ciblées avec l'état actuel.

Si la résolution ne peut pas être établie, signaler le problème plutôt que lancer automatiquement une recherche exhaustive de l'historique.

## 22. Périmètre des références

Conserver la recherche des références dans :

- La documentation Markdown.
- Les relations Obsidian.
- Les front matters YAML.
- Les fichiers JSON, YAML et TOML reconnus.
- Les configurations.
- Les workflows.
- Les scripts.
- Les tests.
- Le code source.
- Les templates.
- Les Skills.
- Les instructions des agents.
- Les configurations VS Code.
- Les changelogs.

Distinguer les véritables références des simples occurrences textuelles.

Ne pas effectuer de remplacement global arbitraire dans le code source.

Respecter les exclusions configurées, les fichiers historiques protégés et les limites du dépôt.

## 23. Résolution historique

Pour les références anciennes :

- Suivre les renommages et déplacements successifs.
- Vérifier l'identité du fichier cible.
- Détecter la réutilisation d'anciens chemins.
- Préserver les références Git explicitement historiques.
- Rechercher une archive ou une révision Git valide lorsqu'un document a été supprimé.
- Ne jamais inventer une destination.
- Ne jamais supprimer silencieusement une référence ambiguë.
- Ne pas remplacer un chemin fonctionnel nécessaire au code par une URL Git historique.

Git reste la source de vérité historique.

SQLite reste un cache local facultatif, reconstructible et exclu de Git.

Ne pas créer de fichier JSON permanent contenant l'intégralité des renommages historiques.

---

# PARTIE G — SÉPARATION STRICTE DES RESPONSABILITÉS DES AGENTS

## 24. Règle fondamentale

**L'agent IA qui réalise une tâche de développement ne doit jamais commiter son propre travail.**

Une autre IA doit obligatoirement être chargée de la création des commits.

Cette règle doit être intégrée aux instructions globales, aux Skills, aux workflows et aux mécanismes d'orchestration de DevBlueprint.

Ne pas considérer qu'un même agent peut automatiquement devenir responsable du commit à la fin de sa tâche.

Lorsque le système d'orchestration permet d'identifier les agents, vérifier cette séparation.

Ne pas prétendre qu'un simple message Git permet à lui seul de garantir l'identité réelle de l'agent.

## 25. Agent développeur

L'agent développeur doit :

- Réaliser les modifications demandées.
- Exécuter les tests nécessaires à sa tâche.
- Documenter son travail selon les conventions existantes.
- Mettre à jour les éléments M/F/ST concernés.
- Signaler les éventuels problèmes rencontrés.
- Fournir les informations nécessaires à l'agent responsable des commits.

L'agent développeur ne doit pas :

- Créer de commit Git.
- Créer de commit de changelog.
- Créer de commit de maintenance.
- Déclencher systématiquement la maintenance globale.
- Effectuer de push.
- Modifier l'historique Git.

Il peut avoir terminé une tâche alors que d'autres tâches sont encore en cours et qu'aucun commit n'est prévu immédiatement.

Les commandes de réparation documentaire ciblées restent disponibles lorsqu'elles sont nécessaires au développement lui-même, sans constituer une obligation à la fin de chaque tâche.

## 26. Agent responsable des commits

L'agent responsable des commits doit être distinct des agents ayant réalisé les tâches qu'il doit commiter.

Il doit :

- Analyser les modifications réalisées.
- Déterminer le périmètre des changements à enregistrer.
- Respecter la demande de l'utilisateur concernant le nombre et le découpage des commits.
- Identifier les dépendances entre les changements.
- Préparer les informations sémantiques nécessaires au changelog.
- Effectuer les validations préalables.
- Créer les commits fonctionnels.
- Créer les commits du changelog associés.
- Déclencher une seule maintenance à la fin de la session.
- Créer le commit de maintenance si nécessaire.
- Effectuer les validations finales.
- Transmettre un rapport synthétique à son supérieur.

Il ne doit pas réécrire ou corriger substantiellement le développement d'un autre agent pour masquer des problèmes détectés.

Si une correction fonctionnelle est nécessaire, la transmettre à un agent développeur conformément au workflow existant.

## 27. Agent supérieur

L'agent supérieur doit :

- Examiner les résultats du développement.
- Vérifier le découpage des commits lorsque cela est nécessaire.
- Examiner les éventuels problèmes de maintenance.
- Vérifier les résultats des validations.
- Accepter ou refuser les commits locaux.
- Autoriser le push.

L'agent supérieur ne doit pas être obligé de réaliser lui-même les commits de changelog ou de maintenance.

L'agent responsable des commits doit pouvoir créer directement ces commits lorsqu'ils sont valides.

---

# PARTIE H — SESSIONS DE COMMIT

## 28. Introduire la notion de session de commit

Créer ou étendre un mécanisme permettant de regrouper plusieurs opérations de commit dans une seule session.

Une session correspond à une intervention de l'agent chargé d'enregistrer un ensemble de modifications conformément à la demande de l'utilisateur.

Une session peut contenir :

- Un seul commit fonctionnel.
- Plusieurs commits fonctionnels.
- Les commits du changelog associés.
- Au maximum un commit de maintenance final.

La maintenance ne doit pas être déclenchée après chaque commit fonctionnel.

Elle doit être déclenchée uniquement lorsque l'ensemble des commits prévus dans la session a été réalisé.

## 29. Informations de session

Le programme doit pouvoir identifier :

- Le SHA précédant la session.
- La branche concernée.
- Le worktree concerné.
- Les commits fonctionnels prévus.
- Les commits fonctionnels effectivement réalisés.
- Les commits du changelog associés.
- Le périmètre des modifications.
- Les éventuels problèmes non résolus.
- Le mode de maintenance à utiliser.
- Le commit de maintenance final.
- Les résultats des validations.
- Le statut final de la session.

Utiliser les mécanismes existants et les métadonnées Git autant que possible.

Si un état temporaire de session est nécessaire, utiliser un fichier léger dans un emplacement local exclu de Git.

Ne pas créer une base de données permanente contenant toutes les sessions historiques lorsque Git et les registres existants suffisent.

Prévoir une reprise sûre après interruption d'une session.

## 30. Gestion du nombre de commits

Respecter strictement la demande de l'utilisateur.

Exemples :

- Si l'utilisateur demande un seul commit, créer un seul commit fonctionnel pour les modifications concernées.
- Si l'utilisateur demande un découpage en trois commits, créer trois commits fonctionnels cohérents.
- Si l'utilisateur demande de séparer les modifications par fonctionnalité, préparer un découpage adapté.
- Si plusieurs agents ont travaillé sur des tâches différentes, utiliser les informations disponibles pour identifier les périmètres correspondants.
- Si aucun commit n'est demandé ou autorisé par le workflow, ne pas démarrer automatiquement une session.

Les commits de changelog et de maintenance sont des commits techniques supplémentaires.

Ils ne doivent pas être comptabilisés comme des commits fonctionnels dans le nombre demandé par l'utilisateur.

## 31. Découpage des changements non poussés

Lorsque l'utilisateur demande de séparer les modifications non poussées en plusieurs commits, l'agent responsable doit pouvoir préparer un découpage cohérent.

Distinguer deux cas :

### Modifications non encore commitées

Sélectionner les modifications correspondant à chaque commit fonctionnel.

Préserver les modifications destinées aux commits suivants.

Ne pas utiliser systématiquement `git add .`.

### Modifications déjà commitées mais non poussées

Autoriser leur réorganisation uniquement lorsque l'utilisateur l'a explicitement demandée.

Avant toute réorganisation :

- Vérifier l'état réel du dépôt et des références distantes pertinentes.
- Identifier précisément les commits concernés.
- Vérifier qu'ils ne sont pas déjà publiés ou utilisés par une autre branche ou un autre agent.
- Conserver un point de sauvegarde Git permettant de restaurer les commits locaux.
- Préserver les modifications indexées et non indexées.
- Vérifier les associations existantes entre commits fonctionnels, changelogs et maintenances.

Ne jamais réécrire automatiquement un historique déjà partagé.

Ne jamais effectuer de force-push dans ce workflow.

Ne jamais utiliser automatiquement `git reset --hard`.

---

# PARTIE I — COMMITS FONCTIONNELS ET COMMITS DU CHANGELOG

## 32. Principe fondamental

**Chaque commit fonctionnel doit posséder son propre commit de changelog distinct.**

L'agent responsable des commits doit respecter l'ordre suivant :

```text
Commit fonctionnel 1
Commit changelog 1

Commit fonctionnel 2
Commit changelog 2

Commit fonctionnel 3
Commit changelog 3
```

Ne pas attendre la fin de tous les commits fonctionnels pour créer un unique commit du changelog.

Ne pas fusionner systématiquement les changements de changelog avec le commit fonctionnel.

La séparation doit permettre d'identifier clairement le développement et les modifications de traçabilité associées.

## 33. Workflow pour chaque commit fonctionnel

Pour chaque commit fonctionnel prévu :

1. Identifier son périmètre.
2. Préparer les modifications à enregistrer.
3. Exécuter les contrôles préalables obligatoires.
4. Préparer les informations sémantiques nécessaires au changelog.
5. Créer le commit fonctionnel.
6. Récupérer son SHA réel.
7. Appeler le générateur du changelog existant.
8. Enregistrer l'entrée correspondant à ce SHA.
9. Générer les modifications nécessaires du registre et du changelog.
10. Créer immédiatement le commit du changelog associé.
11. Passer au commit fonctionnel suivant si nécessaire.

Ne pas lancer la maintenance globale entre ces étapes.

Le générateur du changelog doit utiliser le commit fonctionnel réellement créé, et non l'intégralité des modifications encore présentes dans le worktree.

Il ne doit pas inclure les modifications fonctionnelles prévues pour les commits suivants.

## 34. Génération du changelog

Réutiliser les mécanismes existants de génération programmatique.

L'agent doit uniquement fournir les informations sémantiques qui nécessitent son analyse.

Le programme doit prendre en charge :

- Le formatage.
- Les catégories.
- Les Gitmojis.
- Les scopes.
- Les SHA.
- Les dates.
- Les versions.
- Les références.
- La résolution des intitulés.
- L'insertion dans le registre canonique.
- La génération du Markdown.
- Les index concernés.

Ne pas demander à l'agent de relire ou réécrire l'intégralité du changelog pour y ajouter une entrée.

Si le programme peut générer un message de commit de changelog adapté, l'agent doit le réutiliser.

## 35. Périmètre du commit de changelog

Le commit de changelog doit uniquement contenir les modifications nécessaires à la traçabilité du commit fonctionnel associé.

Il peut notamment contenir :

- Le changelog Markdown.
- Les modifications du registre canonique correspondant.
- Les index générés directement liés au changelog.
- Les archives de changelog lorsque le changement de version les rend nécessaires.

Il ne doit pas contenir :

- Les modifications fonctionnelles prévues pour le commit suivant.
- Des corrections de code indépendantes.
- La maintenance globale du dépôt.
- Des modifications locales provenant d'autres agents.
- Des fichiers sans rapport avec l'entrée du changelog.

Les corrections automatiques de nommage, de références et de synchronisation générale doivent attendre la maintenance finale de la session.

---

# PARTIE J — WORKFLOWS DE COMMIT

## 36. Cas d'une session contenant un seul commit fonctionnel

Exemple :

```text
IA développeuse
    ↓
Développement et tests
    ↓
IA responsable des commits
    ↓
Contrôles préalables
    ↓
Commit fonctionnel A
    ↓
Génération du changelog A
    ↓
Commit changelog A
    ↓
Maintenance ciblée
    ↓
Commit de maintenance si nécessaire
    ↓
Validation finale
    ↓
Rapport au supérieur
```

La maintenance doit être ciblée sur les changements du commit fonctionnel A et sur les modifications générées pendant la session.

Elle doit rechercher les références affectées dans les fichiers actuels du dépôt.

Ne pas effectuer une maintenance globale coûteuse lorsque les changements d'un seul commit suffisent.

Nombre total de commits :

- Un commit fonctionnel.
- Un commit de changelog.
- Zéro ou un commit de maintenance.

Soit deux ou trois commits.

## 37. Cas d'une session contenant plusieurs commits fonctionnels

Exemple avec trois commits demandés :

```text
Commit fonctionnel A
Commit changelog A
        ↓
Commit fonctionnel B
Commit changelog B
        ↓
Commit fonctionnel C
Commit changelog C
        ↓
UNE SEULE MAINTENANCE GLOBALE
        ↓
Commit de maintenance si nécessaire
        ↓
Validation finale
        ↓
Rapport au supérieur
```

Dans ce cas :

- Ne pas exécuter `after-commit` après le commit A.
- Ne pas exécuter `after-commit` après son changelog.
- Ne pas exécuter `after-commit` après le commit B.
- Ne pas exécuter `after-commit` après son changelog.
- Attendre que le dernier commit fonctionnel et son changelog soient enregistrés.
- Exécuter ensuite une seule maintenance globale sur l'ensemble du dépôt actuel.

Cette règle s'applique quel que soit le nombre de commits fonctionnels.

## 38. Calcul du nombre total de commits

Pour une session contenant N commits fonctionnels :

```text
N commits fonctionnels
N commits de changelog
0 ou 1 commit de maintenance
```

Nombre total :

```text
2 × N + éventuel commit de maintenance
```

Exemples :

| Commits fonctionnels | Commits changelog | Maintenance | Total maximum |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 3 |
| 2 | 2 | 1 | 5 |
| 3 | 3 | 1 | 7 |
| 5 | 5 | 1 | 11 |
| 10 | 10 | 1 | 21 |

La maintenance ne doit être exécutée qu'une seule fois par session normale, indépendamment du nombre de commits fonctionnels.

Une tentative de reprise après erreur doit reprendre le même cycle plutôt que créer une nouvelle série de commits techniques.

---

# PARTIE K — ORCHESTRATEUR GLOBAL APRÈS COMMIT

## 39. Commande principale

Créer ou étendre :

```bash
blueprint git after-commit
```

Cette commande doit être le point d'entrée principal de la maintenance automatique.

Lorsqu'une session existe, la commande doit pouvoir identifier automatiquement :

- Les commits fonctionnels de la session.
- Les commits de changelog associés.
- Le nombre de commits fonctionnels.
- Le mode de maintenance à utiliser.

L'agent ne doit pas être obligé de fournir manuellement chaque SHA lorsque le programme peut les retrouver de manière fiable.

Attention : HEAD correspondra généralement au dernier commit du changelog.

Ne pas confondre le dernier commit du changelog avec le dernier commit fonctionnel.

## 40. Sélection automatique du mode

| Situation | Mode |
|---|---|
| Session contenant un commit fonctionnel | Maintenance ciblée |
| Session contenant plusieurs commits fonctionnels | Maintenance globale du dépôt |
| Aucun commit fonctionnel dans la session | Aucune maintenance automatique |
| Maintenance oubliée pour un commit précis | Maintenance ciblée |
| Maintenance oubliée pour plusieurs commits | Maintenance groupée ou globale |
| Audit ou maintenance générale explicite | Maintenance globale |
| HEAD correspondant à une maintenance terminale valide | Aucun nouveau cycle |

L'agent doit normalement pouvoir utiliser la même commande quelle que soit la taille de la session.

## 41. Maintenance ciblée

Permettre également une invocation explicite :

```bash
blueprint git after-commit --commit "<SHA>"
```

Réutiliser notamment le mécanisme équivalent à :

```bash
blueprint docs links repair --commit "<SHA>" --apply
```

Comparer directement le commit sélectionné avec son parent et tenir compte des modifications générées pendant la session.

Ne pas parcourir l'intégralité de l'historique Git lorsque les informations disponibles suffisent.

## 42. Maintenance globale

Permettre une invocation explicite :

```bash
blueprint git after-commit --all
```

Ce mode doit notamment être utilisé pour les sessions contenant plusieurs commits fonctionnels.

Il doit :

- Examiner l'ensemble des fichiers actuels du dépôt.
- Vérifier les conventions de nommage.
- Détecter les références obsolètes.
- Réparer les références affectées.
- Synchroniser les relations documentaires.
- Actualiser les index et les vues générées.
- Vérifier les modules concernés.
- Préparer un seul ensemble cohérent de modifications de maintenance.

Une maintenance globale ne signifie pas automatiquement une analyse exhaustive de l'historique Git.

Privilégier les fichiers actuels, les métadonnées documentaires et les changements cumulés connus de la session.

Ne consulter l'historique ancien que lorsque cela est nécessaire.

## 43. Mutualisation des changements de la session

Lorsque plusieurs commits fonctionnels ont été réalisés, réutiliser les informations disponibles pour l'ensemble de la session.

Par exemple :

```text
Commit A :
docs/guide.md → docs/guide-installation.md

Commit B :
docs/guide-installation.md → docs/installation.md

Commit C :
docs/installation.md → docs/guides/installation.md
```

La maintenance doit pouvoir résoudre directement :

```text
docs/guide.md
→ docs/guides/installation.md
```

Ne pas effectuer trois réparations indépendantes.

Construire une correspondance finale des changements cumulés.

Prendre en compte :

- Les renommages successifs.
- Les déplacements de dossiers.
- Les fichiers supprimés.
- Les chemins réutilisés.
- Les modifications d'ancres.
- Les modifications introduites par les commits du changelog.
- Les nouveaux documents.
- Les opérations automatiques de maintenance.

Ne pas se limiter à une comparaison des états initial et final lorsqu'une opération intermédiaire est nécessaire pour établir l'identité réelle d'un document.

Utiliser au besoin les différences ciblées des commits de la session, sans parcourir les commits historiques sans rapport.

## 44. Opérations prises en charge

L'orchestrateur doit pouvoir prendre en charge les opérations suivantes :

1. Identification de la session et des commits concernés.
2. Vérification des commits du changelog associés.
3. Inventaire des fichiers et changements concernés.
4. Validation et normalisation des noms de fichiers.
5. Validation et normalisation des dossiers M et F.
6. Détection des déplacements et suppressions.
7. Réparation des références affectées.
8. Actualisation des intitulés des références.
9. Synchronisation des relations documentaires.
10. Régénération des backlinks.
11. Synchronisation des fiches de tags.
12. Actualisation des registres et index JSON.
13. Actualisation des changelogs et archives lorsque nécessaire.
14. Exécution des formateurs activés.
15. Exécution des opérations des autres modules concernés.
16. Exécution des validations nécessaires.
17. Préparation du message du commit de maintenance.
18. Génération d'un rapport synthétique.

Respecter les dépendances entre les opérations.

Ne pas considérer cette liste comme une succession rigide de commandes CLI indépendantes.

Privilégier les appels directs aux composants Python existants.

Ne pas générer une seconde entrée de changelog pour un commit fonctionnel déjà correctement enregistré.

---

# PARTIE L — ORCHESTRATEUR MODULAIRE

## 45. Déclaration des opérations

Chaque module DevBlueprint doit pouvoir déclarer, selon les mécanismes existants :

- Les opérations qu'il fournit.
- Les conditions de déclenchement.
- Les dépendances entre opérations.
- Les fichiers ou données concernés.
- Le caractère obligatoire ou facultatif de l'opération.
- Les validations nécessaires.
- Les possibilités de correction automatique.
- Les modes ciblés et globaux supportés.

Exemple indicatif :

```yaml
git_lifecycle:
  before_functional_commit:
    - git.validate
    - security.check
    - commit.validate

  after_functional_commit:
    - changelog.record
    - changelog.render

  after_session:
    - documentation.naming
    - documentation.links
    - documentation.sync
    - documentation.tags
    - changelog.sync
    - formatting
    - validation
    - maintenance.report

  before_push:
    - changelog.coverage
    - documentation.check
    - repository.validate
```

Adapter cette configuration à l'architecture modulaire existante.

Ne pas introduire un deuxième système de configuration si les modules disposent déjà d'un mécanisme adapté.

L'ajout d'un nouveau module ne doit pas nécessiter de modifier systématiquement les instructions de tous les agents IA.

## 46. Optimisation des performances

L'orchestrateur ne doit exécuter que les opérations nécessaires.

Mutualiser :

- La récupération des différences Git.
- L'inventaire des fichiers.
- La lecture des métadonnées.
- Les recherches textuelles.
- Les plans de renommage.
- Les résolutions des références.
- Les générations documentaires.
- Les validations.

Éviter de parcourir plusieurs fois l'ensemble du dépôt lorsque les mêmes informations peuvent être réutilisées.

Ne pas exécuter une maintenance complète pour chaque commit fonctionnel.

Ne pas reconstruire systématiquement le cache historique.

Ne pas réécrire des fichiers dont le contenu est déjà correct.

## 47. Convergence de la maintenance

Le programme doit pouvoir enchaîner les opérations nécessaires jusqu'à obtenir un état cohérent.

Exemple :

1. Renommer des fichiers.
2. Réparer leurs références.
3. Régénérer les relations documentaires.
4. Actualiser les changelogs.
5. Vérifier les références finales.

Si une opération entraîne une modification nécessitant une nouvelle validation, effectuer cette validation au sein du même cycle de maintenance.

Prévoir une limite explicite au nombre de passes internes.

Détecter les cycles et les opérations qui produisent systématiquement de nouvelles modifications.

En cas de non-convergence, arrêter le traitement et signaler le problème.

Ne jamais créer une succession de commits de maintenance pour tenter d'atteindre un état stable.

---

# PARTIE M — COMMIT DE MAINTENANCE

## 48. Création directe du commit de maintenance

Après l'exécution de `blueprint git after-commit`, si des modifications ont été générées et que les validations nécessaires passent, l'agent responsable des commits doit réaliser directement le commit de maintenance.

Ne pas se limiter à proposer le message au supérieur.

L'agent doit utiliser le message préparé par le programme, sauf si celui-ci ne correspond pas aux modifications réellement effectuées.

Exemple :

```text
🔧 chore(maintenance,documentation): normaliser et synchroniser le projet
```

Le programme doit fournir la liste exacte des fichiers concernés.

L'agent doit inclure uniquement les modifications appartenant à la maintenance.

Ne pas ajouter arbitrairement des modifications locales provenant d'autres tâches ou agents.

Ne pas utiliser un ajout global de tous les fichiers sans vérifier leur périmètre.

Si aucune modification n'a été produite, ne pas créer de commit vide.

Une session ne doit produire qu'un seul commit de maintenance normal.

## 49. Protection des modifications locales

Avant de lancer la maintenance finale, vérifier que les modifications fonctionnelles destinées à la session ont été enregistrées.

Si d'autres modifications locales subsistent :

- Identifier leur origine.
- Préserver leur contenu.
- Ne pas les intégrer au commit de maintenance.
- Utiliser un worktree isolé lorsque cela est pertinent.
- Arrêter la maintenance si son périmètre ne peut pas être isolé de manière sûre.

Ne pas considérer qu'une maintenance globale autorise l'enregistrement de toutes les modifications actuellement présentes dans le dépôt.

## 50. Vérification du commit de maintenance

Le contenu du commit de maintenance doit correspondre aux opérations automatiques autorisées.

Permettre notamment :

- Les renommages déterministes.
- Les réparations de chemins.
- Les corrections d'intitulés.
- Les synchronisations documentaires.
- Les actualisations du changelog.
- Les générations d'index.
- Les formatages configurés.
- Les autres opérations déterministes déclarées par les modules.

Si le moteur détecte des modifications fonctionnelles inattendues, des changements de comportement non autorisés ou des modifications étrangères au plan de maintenance, arrêter le workflow et signaler le problème.

Ne pas utiliser un commit de maintenance pour contourner les obligations des commits fonctionnels.

---

# PARTIE N — CLASSIFICATION DES COMMITS ET ANTI-RÉCURSION

## 51. Trois catégories de commits

Distinguer explicitement :

| Type | Entrée autonome dans le changelog | Déclenche une maintenance |
|---|---|---|
| Fonctionnel | Obligatoire | À la fin de la session |
| Changelog | Non | Non |
| Maintenance automatique | Non, traçabilité associée | Non |

Le programme doit identifier ces catégories de manière fiable.

Ne pas utiliser uniquement le Gitmoji, le titre ou le type du commit.

Un commit fonctionnel peut également être de type `docs` ou `chore`.

## 52. Métadonnées Git

Privilégier les Git trailers ou un mécanisme existant équivalent.

### Commit fonctionnel

```text
✨ feat(documentation): ajouter le moteur de réparation
```

### Commit de changelog

```text
📝 docs(changelog): documenter le moteur de réparation

Blueprint-Commit-Kind: changelog
Blueprint-Changelog-For: <SHA-fonctionnel-complet>
```

### Commit de maintenance d'une session simple

```text
🔧 chore(maintenance): normaliser et synchroniser les références

Blueprint-Commit-Kind: maintenance
Blueprint-Maintenance-For: <SHA-fonctionnel-complet>
```

### Commit de maintenance d'une session multiple

```text
🔧 chore(maintenance): normaliser et synchroniser le projet

Blueprint-Commit-Kind: maintenance
Blueprint-Maintenance-For: <SHA-fonctionnel-A>
Blueprint-Maintenance-For: <SHA-fonctionnel-B>
Blueprint-Maintenance-For: <SHA-fonctionnel-C>
```

Si un mécanisme de session canonique existe, permettre une association fiable avec la session sans imposer inutilement des métadonnées redondantes.

Utiliser les SHA complets dans les métadonnées techniques.

## 53. Vérification des métadonnées

La présence d'un trailer ne doit pas suffire pour considérer un commit comme un commit technique légitime.

Vérifier :

- L'existence du commit fonctionnel référencé.
- Son appartenance à l'historique pertinent.
- La cohérence de l'association.
- Le contenu réel du commit technique.
- Le respect de son périmètre autorisé.
- La cohérence avec le registre du changelog.
- Les preuves de maintenance disponibles.

Un faux trailer ne doit jamais permettre de contourner les validations.

## 54. Interdiction des cycles récursifs

Le comportement suivant est strictement interdit :

```text
Commit fonctionnel
→ Commit changelog
→ Changelog du commit changelog
→ Nouveau commit changelog
→ Nouvelle entrée
→ ...
```

Le comportement suivant est également interdit :

```text
Commit de maintenance
→ Nouvelle maintenance
→ Nouveau commit de maintenance
→ Nouvelle maintenance
→ ...
```

Les commits de changelog ne déclenchent jamais leur propre entrée autonome.

Les commits de maintenance sont terminaux pour leur session.

L'exécution de `after-commit` sur une session déjà terminée doit retourner un résultat compact indiquant que la maintenance a déjà été réalisée.

Ne pas produire de nouvelles modifications.

## 55. Traçabilité de la maintenance

Les corrections automatiques doivent rester traçables sans nécessiter un nouveau cycle de changelog.

Préparer les informations de maintenance avant la création du commit de maintenance.

Pour une session simple, rattacher les corrections au commit fonctionnel concerné.

Pour une session multiple, rattacher les corrections aux commits concernés lorsque leur origine peut être déterminée.

Pour les corrections globales ne pouvant pas être attribuées à un seul commit, utiliser une section ou une association de maintenance commune à la session.

Ne pas inventer une attribution individuelle.

Exemple :

```markdown
### 🔧 Maintenance automatique

- 🔧 chore(roadmap): normaliser 2 dossiers.
- 🔧 chore(documentation): corriger 3 noms de fichiers.
- 🔧 chore(references): réparer 14 références.
- 🔧 chore(documentation): actualiser les relations documentaires.
```

Le commit de maintenance peut contenir les modifications du registre et du changelog décrivant ses propres opérations déterministes.

Ne pas créer un quatrième type de commit uniquement pour documenter cette maintenance.

## 56. Association du SHA de maintenance

Le SHA du commit de maintenance n'existe pas avant la création du commit.

Ne pas tenter d'inscrire ce SHA dans un fichier appartenant à ce même commit.

Retrouver l'association après sa création à partir de Git et des métadonnées de commit.

Les index consultables à la demande peuvent exposer cette association sans nécessiter de nouvelle modification des fichiers versionnés.

Ne pas déclencher une nouvelle écriture du changelog uniquement pour y ajouter le SHA du commit de maintenance.

## 57. Couverture du changelog

Adapter les contrôles existants de couverture du changelog.

Tous les commits significatifs doivent rester traçables.

Un commit fonctionnel doit posséder une entrée détaillée et un commit de changelog associé.

Un commit de changelog valide doit être considéré comme couvert par l'entrée qu'il enregistre.

Un commit de maintenance correctement identifié, validé et rattaché à sa session doit être considéré comme couvert par sa traçabilité de maintenance.

Ne pas introduire d'exception générale pour les commits `docs` ou `chore`.

Préserver la compatibilité avec les merges et les commits historiques.

---

# PARTIE O — CONSERVATION DES ÉVOLUTIONS DU CHANGELOG

## 58. Structure du changelog

Conserver toutes les exigences précédemment validées :

- Changelog principal limité à la version majeure actuelle.
- Archivage des anciennes versions majeures dans `changelog/`.
- Un fichier d'archive par version majeure.
- Aucun sommaire de versions dans les changelogs Markdown.
- Aucun regroupement des commits sous des sections parentes de version.
- Présentation chronologique inverse.
- Conservation des séparateurs de changement de version.
- Résumés de version de cinq lignes maximum.
- Navigation précédente et suivante entre les versions.
- Navigation entre plusieurs fichiers d'archive.
- Actualisation automatique des chemins relatifs.
- Intitulés des références utilisant les noms réels des fichiers sans extension.
- Conservation des Gitmojis, types, scopes et SHA.
- Traçabilité détaillée des merges.
- Conservation du registre canonique existant.

Ne pas perdre d'informations historiques pendant les migrations.

## 59. Archives et navigation

Structure cible indicative :

```text
CHANGELOG.md
changelog/
├── CHANGELOG-V0.md
├── CHANGELOG-V1.md
└── index.json
```

Le fichier principal contient uniquement la version majeure actuelle.

Les flèches doivent pointer automatiquement vers le fichier contenant la version ciblée.

Exemple depuis la V2 :

```markdown
[← Version précédente : V1.5.0](changelog/CHANGELOG-V1.md#version-150)
```

Les liens internes et les références provenant d'autres documents doivent être actualisés lors des archivages.

Conserver les ancres existantes et les alias compatibles.

Garantir l'unicité des ancres.

L'archivage d'une version majeure ne signifie pas automatiquement qu'elle a été qualifiée ou publiée.

## 60. Index JSON

Conserver un index JSON léger permettant de retrouver les versions, leurs emplacements, leurs ancres et leurs statuts.

Réutiliser les index existants.

Ne pas dupliquer l'intégralité du registre canonique ou de l'historique Git.

Les associations dynamiques entre commits fonctionnels, changelogs et maintenances peuvent être calculées à la demande.

---

# PARTIE P — CONTRÔLES AVANT COMMIT ET AVANT PUSH

## 61. Commande before-commit

Conserver ou créer :

```bash
blueprint git before-commit
```

Cette commande doit être réservée aux contrôles nécessaires avant la création d'un commit.

Elle ne doit pas déclencher systématiquement toute la maintenance documentaire.

Prévoir notamment :

- Vérification du périmètre du commit.
- Validation des règles Git.
- Vérification des informations obligatoires du commit.
- Contrôles de sécurité.
- Validations fonctionnelles obligatoires configurées.
- Détection des conflits et états Git incohérents.

Adapter les contrôles selon la catégorie du commit.

Ne pas appliquer les mêmes obligations documentaires à un commit fonctionnel, à un commit du changelog et à un commit de maintenance.

Les problèmes temporairement réparables pendant la maintenance finale peuvent être différés selon les règles explicitement définies.

Ne jamais différer un contrôle de sécurité obligatoire.

## 62. Commande before-push

Créer ou étendre :

```bash
blueprint git before-push
```

Cette commande doit effectuer une validation finale en lecture seule.

Vérifier notamment :

- La couverture du changelog.
- Les associations entre commits fonctionnels et commits du changelog.
- Les associations entre sessions et commits de maintenance.
- L'absence de session de commit inachevée.
- L'absence de maintenance obligatoire non réalisée.
- Les conventions de nommage.
- Les références documentaires.
- Les relations documentaires.
- Les index générés.
- Les statuts des validations obligatoires.
- Les autres contrôles configurés par le projet.

Vérifier l'état réellement destiné au push, et non uniquement le contenu actuel non commité du worktree.

Ne pas modifier les fichiers.

Ne pas créer de commit.

Ne pas déclencher automatiquement une nouvelle maintenance.

Ne pas effectuer automatiquement de push.

Si des problèmes obligatoires subsistent, bloquer la publication.

## 63. Intégration aux hooks Git

Adapter les hooks Git et les workflows existants pour respecter ce nouveau cycle.

Les hooks de validation doivent rester en lecture seule.

Ils ne doivent pas déclencher automatiquement `after-commit` à chaque création de commit.

Le déclenchement de la maintenance doit être contrôlé par la fin de session.

Autoriser uniquement les incohérences temporaires explicitement prévues par le cycle local.

Ne pas permettre leur publication avant la validation finale.

La CI doit conserver les contrôles nécessaires sur l'état publié.

---

# PARTIE Q — RAPPORTS ET CONSOMMATION DE TOKENS

## 64. Résultat compact après chaque commit fonctionnel

Après la création du commit fonctionnel et de son changelog, retourner un résultat compact.

Exemple :

```json
{
  "status": "recorded",
  "functional_commit": "a1b2c3d",
  "changelog_commit": "b2c3d4e",
  "maintenance": "deferred_until_session_end"
}
```

Ne pas demander à l'IA de recevoir l'intégralité du changelog.

## 65. Résultat de la maintenance finale

Exemple pour une session multiple :

```json
{
  "status": "maintenance_required",
  "functional_commits": 3,
  "changelog_commits": 3,
  "maintenance_mode": "global",
  "files_renamed": 3,
  "directories_renamed": 2,
  "links_repaired": 14,
  "relations_updated": 8,
  "files_modified": 18,
  "unresolved": 0,
  "validation": "passed",
  "suggested_commit_message": "🔧 chore(maintenance): normaliser et synchroniser le projet"
}
```

Permettre de retrouver la liste exacte des fichiers à inclure dans le commit de maintenance.

Ne pas retourner :

- L'intégralité du changelog.
- L'intégralité des diffs Git.
- Tous les liens analysés.
- Toutes les relations documentaires.
- L'intégralité de l'historique Git.
- Le contenu complet des index ou caches.

En cas d'erreur, retourner uniquement les problèmes nécessitant une intervention.

## 66. Rapport final au supérieur

Après la création du commit de maintenance et les validations finales, transmettre au supérieur un résultat synthétique.

Exemple :

```json
{
  "status": "ready_for_review",
  "session_base": "e1f2a3b",
  "functional_commits": [
    {
      "commit": "a1b2c3d",
      "changelog": "b2c3d4e"
    },
    {
      "commit": "c3d4e5f",
      "changelog": "d4e5f6a"
    },
    {
      "commit": "e5f6a7b",
      "changelog": "f6a7b8c"
    }
  ],
  "maintenance": {
    "mode": "global",
    "executions": 1,
    "commit": "a7b8c9d",
    "files_renamed": 3,
    "directories_renamed": 2,
    "links_repaired": 14,
    "relations_updated": 8
  },
  "validation": "passed",
  "unresolved": 0,
  "pushed": false
}
```

Utiliser les SHA complets dans les données techniques.

Le supérieur doit pouvoir retrouver précisément les commits pour les examiner ou revenir en arrière si nécessaire.

## 67. Gestion des erreurs

Si une opération rencontre une ambiguïté ou une erreur :

- Préserver les commits fonctionnels déjà réalisés.
- Préserver les commits du changelog valides.
- Conserver ou restaurer de manière sûre les modifications de maintenance.
- Préserver les modifications locales indépendantes.
- Ne pas créer de commit de maintenance invalide.
- Ne pas effectuer de push.
- Retourner uniquement les informations nécessaires à la résolution.

Ne pas relancer indéfiniment la maintenance.

Permettre la reprise d'une session interrompue sans recréer les commits déjà correctement enregistrés.

---

# PARTIE R — SKILLS ET INSTRUCTIONS DES AGENTS

## 68. Mise à jour des Skills existantes

Identifier les Skills existantes relatives à :

- Git.
- Changelog.
- Documentation.
- Nommage.
- Réparation des références.
- Gestion du cycle de développement.
- Orchestration des agents.

Réutiliser et étendre les Skills existantes plutôt que multiplier les Skills redondantes.

Distribuer les modifications via les mécanismes de DevBlueprint, notamment pour Codex et Hermes.

Les Skills doivent rester courtes.

Elles ne doivent pas contenir les algorithmes implémentés par Python.

## 69. Instructions destinées aux agents développeurs

Intégrer une règle équivalente à :

```markdown
# Development workflow

Implement and test the assigned task.

Update the required project documentation.

Never commit your own work.

Never push changes.

Do not run repository-wide maintenance when
finishing an individual development task.

Report the completed work to the supervising
or commit-responsible agent.
```

Cette règle doit être présente dans les instructions appropriées et non uniquement dans une Skill que l'agent pourrait ne pas charger.

## 70. Skill destinée à l'agent responsable des commits

Adapter la Skill Git pour imposer le nouveau workflow.

Exemple indicatif :

```markdown
# Commit workflow

Only a separate commit-responsible agent may
commit another agent's development work.

Determine the functional commit split requested
by the user.

For each planned functional commit:

1. Select the corresponding changes.
2. Run required pre-commit validations.
3. Create the local functional commit.
4. Generate its changelog entry.
5. Create its dedicated changelog commit.

Do not run maintenance between functional
commits or changelog commits.

After all planned commits are complete:

1. Run blueprint git after-commit once.
2. Use targeted maintenance for one functional
   commit.
3. Use repository-wide maintenance for multiple
   functional commits.
4. Commit validated maintenance changes if needed.
5. Run final read-only validation.
6. Report the session commits to the supervisor.

Never start a new maintenance cycle from a
changelog or maintenance commit.

Never push without authorization.

Do not invoke individual maintenance commands
when they are handled by the orchestrator.
```

Si le programme peut automatiquement sélectionner le mode de maintenance à partir de la session, ne pas demander à l'IA de prendre elle-même cette décision.

## 71. Skill de maintenance documentaire

Conserver la connaissance des commandes spécifiques pour les opérations indépendantes du workflow normal de commit.

Notamment :

```bash
blueprint docs links repair --changed --apply
blueprint docs links repair --commit HEAD --apply
blueprint docs links repair --commit "<SHA>" --apply
blueprint docs links repair --all --apply
blueprint docs naming repair --all --apply
```

Conserver également les modes explicites de déplacement, de suppression et les opérations groupées.

Cependant, lorsqu'un agent exécute une session normale de commit, il doit privilégier :

```bash
blueprint git after-commit
```

Ne pas lancer les commandes individuelles lorsqu'elles sont déjà prises en charge par l'orchestrateur.

---

# PARTIE S — COMMANDES RÉCAPITULATIVES

## 72. Cycle Git

Prévoir des opérations équivalentes à :

```bash
blueprint git before-commit

blueprint git after-commit
blueprint git after-commit --commit "<SHA>"
blueprint git after-commit --all
blueprint git after-commit --dry-run
blueprint git after-commit --json
blueprint git after-commit --verbose
blueprint git after-commit --list

blueprint git before-push
```

Si nécessaire, ajouter des commandes légères de gestion des sessions.

Exemples indicatifs :

```bash
blueprint git session start
blueprint git session status
blueprint git session finish
```

Éviter de multiplier les appels imposés à l'IA.

Si `session finish` existe, cette commande peut directement déclencher la maintenance finale équivalente à `after-commit`.

Ne pas demander à l'agent d'exécuter successivement les deux commandes si elles réalisent la même opération.

Réutiliser en priorité les commandes et mécanismes existants.

## 73. Nommage documentaire

```bash
blueprint docs naming check
blueprint docs naming check --changed
blueprint docs naming check --commit "<SHA>"

blueprint docs naming repair --changed --apply
blueprint docs naming repair --commit "<SHA>" --apply
blueprint docs naming repair --all --apply
blueprint docs naming repair --all --dry-run
```

## 74. Réparation documentaire

```bash
blueprint docs links check
blueprint docs links check --changed
blueprint docs links check --commit "<SHA>"

blueprint docs links repair --changed --apply
blueprint docs links repair --commit HEAD --apply
blueprint docs links repair --commit "<SHA>" --apply
blueprint docs links repair --all --apply

blueprint docs links repair --move "<old>" "<new>" --apply
blueprint docs links repair --delete "<path>" --apply
blueprint docs links repair --batch "<operations.json>" --apply
```

Conserver les autres commandes déjà définies pour la prévisualisation, la gestion du cache, la vérification des liens externes et la consultation historique.

---

# PARTIE T — MIGRATION ET COMPATIBILITÉ

## 75. Migration documentaire

Appliquer les nouvelles conventions au dépôt DevBlueprint existant.

La migration doit :

1. Inventorier les jalons et fonctionnalités.
2. Déterminer leurs descriptions courtes.
3. Vérifier la limite de 10 mots.
4. Préparer les renommages des dossiers M et F.
5. Identifier les noms de fichiers non conformes.
6. Normaliser les préfixes documentaires.
7. Calculer les correspondances entre anciens et nouveaux chemins.
8. Réparer les références entrantes et sortantes.
9. Corriger les intitulés générés contenant des identifiants techniques inutiles.
10. Régénérer les relations documentaires.
11. Régénérer les backlinks et fiches de tags.
12. Actualiser les changelogs et leurs archives.
13. Actualiser les index documentaires.
14. Vérifier les empreintes des sections générées.
15. Vérifier l'intégrité de la roadmap.
16. Vérifier l'ensemble des références reconnues.

Prévisualiser la migration avant application.

Ne perdre aucune donnée.

Ne modifier aucun identifiant canonique sans nécessité.

La migration doit être idempotente.

## 76. Compatibilité avec l'historique existant

Ne pas réécrire les anciens commits uniquement pour leur appliquer les nouvelles catégories.

Préserver les anciens mécanismes de couverture du changelog lorsque cela est nécessaire pour les historiques antérieurs à cette évolution.

Définir explicitement à partir de quel état ou de quelle version du socle les nouvelles règles de session deviennent obligatoires.

Vérifier que les merges et la consolidation des changelogs reconnaissent correctement les couples commit fonctionnel / commit changelog ainsi que les commits de maintenance.

## 77. Compatibilité avec les projets enfants

Distribuer les nouvelles conventions, commandes, schémas, Skills et mécanismes de maintenance via le système de distribution existant.

Vérifier leur compatibilité avec :

- Copier.
- Les projets enfants existants.
- Les nouveaux projets.
- Les mises à jour du socle.
- Les personnalisations locales.
- Les branches existantes.
- Les merges.
- Les worktrees.
- Windows et Linux.
- Les environnements Docker.

Ne pas imposer les noms des jalons propres à DevBlueprint aux projets enfants.

Chaque projet doit générer ses descriptions à partir de sa propre roadmap.

Préserver les données et configurations propres aux projets enfants.

Ne pas distribuer les caches historiques et états temporaires de session comme des données métier.

---

# PARTIE U — TESTS ET VALIDATIONS

## 78. Tests du nommage

Ajouter des tests couvrant :

- Création d'un dossier M avec description.
- Création d'un dossier F avec description.
- Génération depuis le titre.
- Limite de 10 mots.
- Préservation des identifiants.
- Résolution par identifiant malgré la description.
- Description manquante.
- Préfixes documentaires en minuscules.
- Renommages modifiant uniquement la casse.
- Collisions.
- Types documentaires inconnus.
- Fichiers ne devant pas être renommés.
- Renommages de dossiers imbriqués.
- Migration idempotente.

## 79. Tests des références générées

Couvrir :

- Relations documentaires contenant des identifiants techniques.
- Intitulés utilisant des SHA.
- Utilisation du véritable nom du fichier.
- Suppression de l'extension dans l'intitulé.
- Préservation des intitulés manuels.
- Actualisation des références après renommage.
- Actualisation des chemins relatifs.
- Recalcul des empreintes des sections générées.
- Préservation des documents historiques.
- Mutualisation du générateur d'intitulés.
- Changelogs, backlinks et fiches de tags.

Ajouter explicitement un test de non-régression reproduisant le problème du document :

```text
M001-F006-P002-reference.md
```

Vérifier que le générateur ne produit plus d'intitulé commençant par un identifiant technique PRM suivi d'une longue empreinte lorsque le véritable nom du fichier cible est disponible.

## 80. Tests des responsabilités des agents

Couvrir :

- Agent développeur terminant une tâche sans créer de commit.
- Plusieurs agents développeurs travaillant avant une session de commit.
- Transmission du travail à un agent distinct.
- Déclenchement du workflow uniquement par l'agent responsable des commits.
- Absence de maintenance globale obligatoire à la fin d'une tâche.
- Vérification de la séparation des rôles lorsque le système d'orchestration permet d'identifier les agents.
- Autorisation du push par le supérieur.

## 81. Tests des sessions de commit

Couvrir :

- Session contenant un seul commit fonctionnel.
- Session contenant deux commits fonctionnels.
- Session contenant plusieurs commits fonctionnels.
- Session interrompue.
- Reprise d'une session interrompue.
- Session sans commit fonctionnel.
- Session contenant des modifications indépendantes non commitées.
- Détection du SHA précédant la session.
- Détection des commits fonctionnels malgré la présence des commits de changelog.
- Sélection automatique du mode de maintenance.
- Préservation des modifications locales.
- Isolation des sessions entre plusieurs worktrees.
- Découpage de modifications non encore commitées.
- Réorganisation explicitement demandée de commits locaux non poussés.
- Refus de réécrire un historique partagé.

## 82. Tests des commits du changelog

Vérifier :

- Qu'un commit fonctionnel possède son propre commit de changelog.
- Que le changelog est commité immédiatement après le commit fonctionnel associé.
- Que plusieurs commits fonctionnels produisent plusieurs commits de changelog distincts.
- Que les SHA correspondent aux véritables commits fonctionnels.
- Que les modifications prévues pour les commits suivants ne sont pas incluses.
- Que le registre et le changelog restent cohérents.
- Qu'un commit de changelog ne déclenche pas sa propre entrée.
- Qu'un commit de changelog ne déclenche pas la maintenance.
- Que la couverture du changelog reconnaît correctement les commits techniques valides.

## 83. Tests de la maintenance

Couvrir :

- Maintenance ciblée après un seul commit fonctionnel.
- Maintenance globale après plusieurs commits fonctionnels.
- Maintenance exécutée une seule fois par session.
- Absence de maintenance intermédiaire.
- Mutualisation des changements cumulés.
- Renommages répartis sur plusieurs commits.
- Suppressions et déplacements successifs.
- Détection de HEAD correspondant au dernier changelog.
- Création du commit de maintenance par l'agent responsable.
- Absence de commit vide.
- Préservation des modifications étrangères à la session.
- Maintenance oubliée après un commit.
- Maintenance à partir d'un ancien commit.
- Blocage en cas de non-convergence.
- Validation finale en lecture seule.
- Blocage du push en cas de maintenance obligatoire inachevée.

## 84. Tests anti-récursion

Vérifier impérativement :

- Qu'un commit de changelog ne déclenche pas une nouvelle génération de changelog pour lui-même.
- Qu'un commit de maintenance ne déclenche pas un nouveau cycle de maintenance.
- Qu'une session normale ne produit qu'un seul commit de maintenance au maximum.
- Qu'un faux trailer ne permet pas de contourner les contrôles.
- Qu'une maintenance déjà terminée ne produit pas de nouvelles modifications lorsqu'elle est relancée.
- Que les opérations non convergentes sont détectées.
- Qu'aucun commit vide n'est créé.
- Que les validations finales ne modifient pas les fichiers.
- Que la couverture du changelog reste complète selon les nouvelles règles.

Utiliser des dépôts Git réels et temporaires pour les tests d'intégration.

## 85. Tests des performances

Mesurer notamment :

- Le temps de normalisation des noms.
- Le temps de réparation des références.
- Le temps de génération d'un changelog.
- Le temps d'une session à un commit fonctionnel.
- Le temps d'une session à plusieurs commits fonctionnels.
- Le temps de maintenance ciblée.
- Le temps de maintenance globale.
- Le nombre d'appels Git.
- Le nombre de parcours des fichiers.
- Le nombre de fichiers réécrits.
- Le volume des résultats retournés aux IA.

Comparer, à périmètre équivalent :

```text
Maintenance après chaque commit
```

avec :

```text
Une maintenance mutualisée à la fin de la session
```

Vérifier que le nouveau fonctionnement évite les appels et analyses redondants.

Ne pas introduire d'optimisations complexes sans bénéfice mesurable.

---

# PARTIE V — DOCUMENTATION ET LIVRAISON

## 86. Traçabilité du développement

Respecter le système documentaire natif de DevBlueprint.

Enregistrer au bon emplacement :

- Le présent prompt.
- Les fonctionnalités et sous-tâches concernées.
- Les décisions techniques.
- Les documents de conception.
- Les résultats de tests.
- Les rapports d'audit.
- Les procédures de migration.
- Les mesures de performances.

Mettre à jour :

- La roadmap.
- Les conventions de nommage.
- Les schémas documentaires.
- Les templates.
- Les générateurs.
- Les commandes CLI.
- Les Skills.
- Les instructions des agents.
- Les workflows Git.
- Les tâches VS Code.
- Les guides utilisateurs.
- Les mécanismes de distribution Copier.

Ne pas attribuer arbitrairement un numéro de version mineure à cette évolution.

Respecter les règles de livraison et de versionnement existantes.

## 87. Critères d'acceptation

Cette évolution sera considérée comme terminée lorsque les conditions suivantes seront satisfaites.

### Nommage

- Les dossiers M et F possèdent une description compréhensible.
- Les descriptions respectent une limite de 10 mots maximum.
- Les identifiants restent stables.
- Les préfixes documentaires reconnus sont en majuscules.
- Les fichiers non concernés ne sont pas renommés arbitrairement.
- Les références sont automatiquement réparées après les renommages.

### Références

- Tous les générateurs utilisent une logique commune de formatage.
- Les identifiants techniques inutiles ne sont plus affichés.
- Les intitulés correspondent aux noms réels des fichiers sans extension.
- Les relations documentaires sont correctement régénérées.
- Les empreintes d'intégrité restent valides.
- Les documents historiques protégés sont préservés.

### Responsabilités

- L'IA développeuse ne commit jamais son propre travail.
- Une autre IA est chargée des commits.
- Une IA terminant une tâche sans commiter n'est pas obligée de lancer la maintenance.
- L'agent supérieur conserve le contrôle de l'autorisation du push.

### Sessions de commit

- L'agent responsable respecte le nombre de commits fonctionnels demandé.
- Chaque commit fonctionnel possède son propre commit de changelog.
- Les commits du changelog sont créés immédiatement après les commits fonctionnels associés.
- Une seule maintenance est réalisée à la fin de la session.
- Une session contenant un seul commit fonctionnel utilise une maintenance ciblée.
- Une session contenant plusieurs commits fonctionnels utilise une maintenance globale du dépôt.
- Les changements sont mutualisés.
- L'agent responsable crée directement le commit de maintenance si nécessaire.
- Aucun commit vide n'est créé.
- Le supérieur reçoit les SHA et un rapport compact.

### Anti-récursion

- Les commits du changelog ne déclenchent pas leur propre entrée autonome.
- Les commits du changelog ne déclenchent pas de maintenance.
- Le commit de maintenance est terminal.
- Une session normale produit au maximum un commit de maintenance.
- La couverture du changelog conserve une traçabilité complète.
- Aucun cycle infini de génération et de commit n'est possible.
- Les validations finales restent en lecture seule.
- Une maintenance non convergente est arrêtée et signalée.

### Intégration

- Les commandes individuelles restent disponibles.
- Les modules peuvent contribuer aux opérations de maintenance.
- Les Skills sont mises à jour.
- Les projets enfants restent compatibles.
- Les tests et validations obligatoires passent.
- Aucun push n'est effectué sans autorisation.

## 88. Rapport final

À la fin de l'implémentation, fournir un rapport synthétique indiquant :

- Les composants existants analysés.
- La cause du problème des intitulés contenant des SHA.
- Les générateurs corrigés.
- Les conventions de nommage adoptées.
- Les dossiers M et F renommés.
- Les fichiers normalisés.
- Les références réparées.
- Les commandes disponibles.
- Les Skills modifiées.
- Le fonctionnement des sessions de commit.
- Les protections anti-récursion.
- Les résultats des tests.
- Les mesures de performances.
- Les éventuels problèmes non résolus.
- Les références vers les documents, audits et rapports de tests.

Ne pas déclarer une fonctionnalité terminée si ses critères d'acceptation ne sont pas satisfaits.

---

# PRINCIPE FINAL

L'agent développeur réalise uniquement son travail, ses tests et sa documentation.

Il ne commit jamais son propre travail.

Un agent distinct intervient lorsque les modifications doivent être commitées.

Pour chaque commit fonctionnel, il crée immédiatement un commit de changelog associé.

Lorsque tous les commits demandés ont été réalisés, il lance une seule maintenance automatique :

```bash
blueprint git after-commit
```

Le programme sélectionne automatiquement le mode adapté :

- Maintenance ciblée pour un commit fonctionnel.
- Maintenance globale du dépôt pour plusieurs commits fonctionnels.

Si la maintenance génère des modifications valides, l'agent responsable réalise directement un unique commit de maintenance.

Il ne déclenche pas un nouveau cycle après ce commit.

Il réalise la validation finale et transmet les résultats au supérieur.

Les commits restent locaux jusqu'à l'autorisation du push.

L'ensemble des opérations déterministes doit être réalisé par DevBlueprint, avec le minimum d'appels aux outils, le minimum de tokens consommés et le maximum de traçabilité.