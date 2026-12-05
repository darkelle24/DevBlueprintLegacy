---
schema_version: 1
id: GUIDE-010
type: guide
title: Gestion des versions, du changelog et des releases
status: implemented
summary: Politiques de versionnement, preuves de publication et adoption du changelog structuré.
tags: [git, changelog, release]
relations:
  - {type: relates_to, target: DEC-003}
  - {type: relates_to, target: DEC-010}
  - {type: relates_to, target: ARC-001}
  - {type: relates_to, target: DES-001}
  - {type: relates_to, target: GUIDE-002}
  - {type: relates_to, target: GUIDE-004}
  - {type: relates_to, target: REF-002}
---

# Gestion des versions, du changelog et des releases

## Version produit et contrats publics

`pyproject.toml` déclare la version produit DevBlueprint. Chaque enfant
choisit une source primaire via `config/git.yml`. Les éventuelles sources
secondaires sont vérifiées par la CLI. Le socle installé possède sa propre
version dans `.blueprint/VERSION`. Le manifeste, les réponses Copier et le
verrou appartiennent au parcours de mise à jour du socle.

| Type | Usage |
| --- | --- |
| 🛠️ PATCH | Correction et stabilisation compatibles |
| 🧩 MINOR | Contrat compatible ou nouvelle fonctionnalité |
| 🧱 MAJOR | Génération fonctionnelle avec product_evolution ou rupture après stabilisation avec semver_strict |
| 🧪 ALPHA, 🔬 BETA, 🎯 RC | Préversions numérotées, liées à leur version finale |
| 🚧 UNRELEASED, 📦 SERIES, 🔖 RELEASE | Travail en cours, famille et commit de release |

La précédence suit SemVer 2.0.0. `0.1.10` suit `0.1.9`.
DevBlueprint sélectionne `policy.versioning: product_evolution`.
Les enfants peuvent choisir `semver_strict`.
[Décision de versionnement](../decisions/DEC-010-versionnement-produit.md)
Une rupture durant `0.x` peut relever d'un MINOR, avec des preuves de
compatibilité et un parcours de migration explicite. Une RC requiert les
contrôles du type final. Le catalogue de versions privilégie les versions
stables, et `--prereleases` inclut les autres canaux. Pour Copier, indiquer
explicitement la référence de préversion lors d'une mise à jour.

Les contrats publics incluent les commandes et formats de sortie de la CLI,
le SDK, les fichiers et schémas distribués, le manifeste de propriété, le
verrou, les points d'intégration Codex et Hermes, les opérations des modules
et les garanties de préservation du parcours Copier. Une modification d'un
de ces contrats doit préciser son impact et les migrations nécessaires.
Voir aussi [les contrats](../reference/contracts.md).

## Source structurée et rattrapage

`config/releases.yml` suit le dossier de configuration déclaré par le
projet. Cette source YAML génère `CHANGELOG.md` et les requêtes JSON.
La politique par défaut est dans
[`release-defaults.yml`](../../code/template/.blueprint/git/release-defaults.yml).
Ses clés `versioning`, `emoji`, `channels`, `breaking_pre_1`, `categories` et `audit`
sont surchargeables sous `policy` dans le fichier projet.

| Clé | Usage |
| --- | --- |
| `target`, `series` | Cible courante et descriptions des familles |
| `entries` | Blocs Markdown éditoriaux indexés par SHA d'intégration, avec modules, compatibilité, migrations, tâches et références |
| `versions` | État, jalon, résumé en cinq lignes maximum, borne Git, précédente, modules, audits, compatibilité, migrations et références documentaires |
| `deployments` | Constats par version : environnement et preuve, éventuellement date et SHA exact |
| `changes` | Identifiant historique, historique ordonné des cibles, version livrée, jalon, priorité, dépendances et références |
| `legacy_archive`, `aliases` | Notes éditoriales initiales et correspondances entre anciennes formes abrégées et SemVer |

Les statuts possibles d'une version sont `planned`, `in-development`,
`deferred`, `abandoned`, `historical` et `published`. Une version déclarée
est lue dans les métadonnées Git ; une candidate possède une fiche active.
Une candidate est validée si les contrôles du SHA exact et les attestations
requises passent. Un déploiement n’implique ni validation ni publication.
Le journal continu, adopté avec `blueprint changelog migrate --timeline`,
retrace la branche sans tenir compte de la publication. Les versions
publiées et les déploiements restent consultables avec `blueprint release
reconcile` et les notes par version avec `blueprint release notes`.

Le schéma 1 reste lisible par la nouvelle CLI sans conversion de données.
Les anciens enregistrements publiés avec tag, SHA, date, borne et résumé
gardent leurs preuves et leurs bornes d’origine, sans ajout rétroactif d’URL.
Les archives 0.1.0 et 0.1.1 ne constituent pas des preuves de publication.
`policy.require_publication_receipt` impose l’URL pour chaque fiche publiée.
Ce contrôle est activé pour DevBlueprint et les nouvelles adoptions du
registre. Ne pas l’activer sur des fiches publiées sans preuve disponible.
Les titres et modifications conservent la convention Gitmoji du projet.
Chaque entrée associe le SHA du premier parent aux changements détaillés.
Un merge consolidé enregistre ses SHA intégrés dans `commits` et les
provenances par ligne sous `consolidation`. Le validateur compare ces
données aux parents Git et refuse les SHA étrangers au merge.

~~~shell
blueprint changelog migrate --timeline --json
blueprint changelog migrate --timeline --apply
blueprint changelog missing --json
blueprint changelog draft --limit 10 --agent codex
blueprint changelog generate --apply
blueprint changelog validate --json
blueprint changelog query --version unreleased --type fix --limit 10 --json
blueprint changelog query --series 0.1.x --json
blueprint changelog index --json
~~~

Sans `--apply`, migration et génération affichent un aperçu. La
migration vérifie les marqueurs et l'historique avant toute écriture.
L'adoption est volontaire pour les enfants existants. Copier conserve
leurs sources, versions, configurations et changelogs projet. Le journal
étant généré, corriger la source en cas de dérive. Si un commit est
manquant, terminer sa couverture dans un commit `docs(changelog)`
qui touche uniquement le journal, ses données ou les deux. Les changements de
l'outil lui-même restent soumis à la couverture.

## Modules et préparation

`blueprint module versions --json` affiche séparément la version du module,
la version de l'outil tiers et l'entrée verrouillée. `blueprint module
compatibility` vérifie le catalogue et les verrous actifs. Un module peut
déclarer `compatibility.blueprint`, `compatibility.dependencies` et
`compatibility.incompatible`. Les expressions suivent le format
[`SimpleSpec`](https://python-semanticversion.readthedocs.io/en/latest/reference.html#semantic_version.SimpleSpec).
`maturity`, `history`, `migrations` et `contracts` complètent le manifeste.
Toute modification d'outil ou de verrou se traite par une mise à jour
explicite.

~~~shell
blueprint release versions --json
blueprint release compare 0.1.9 0.1.10
blueprint release suggest --json
blueprint release prepare --version <version> --dry-run --json
blueprint release notes <version> --consolidated
blueprint release check --version <version> --json
blueprint release verify --version <version> --json
~~~

Le mode de préparation par défaut est en lecture seule. Ajouter
`--apply` pour écrire un brouillon local, avec `--summary` répétable,
`--milestone` et `--compatibility` si leurs valeurs sont établies.
La préparation conserve le numéro déclaré et les références Git.

La suggestion combine les entrées qualifiées, les commits, les documents liés, la compatibilité déclarée, les chemins et les modules. Les champs
sémantiques restent à confirmer. Un PATCH exige un audit ciblé. Un MINOR
ajoute un audit global, les modules, Copier et la roadmap. Un MAJOR ajoute
un audit d'architecture. Une rupture ou des chemins à risque élèvent le
niveau. Les tests, migrations, notes et approbations sont attestés par
l'opérateur et les rapports REV disponibles. La CI n'exécute aucune
publication. La Skill de release distribuée décrit la procédure pour
Codex et Hermes. Le workflow `release-check` génère un rapport JSON en
lecture seule.

Pour un MINOR, rattacher l’audit et la vérification des migrations au SHA
du cycle à clore. Comparer les résultats aux critères du jalon, consigner le
bilan des fonctionnalités livrées en cinq lignes au plus et clore les tâches
appuyées par des preuves. Tracer les reports dans les définitions de la roadmap
et préparer les objectifs et critères du prochain jalon dans la roadmap.
Après accord humain sur les preuves, synchroniser les sources de version,
régénérer le changelog depuis le registre et valider le candidat. Une
incompatibilité en série `0.x` demande une note et, si nécessaire, une
migration vérifiée et communiquée aux projets enfants concernés.

Pour un nouveau projet enfant, activer le journal structuré au moment
souhaité avec `changelog migrate`. Exécuter ensuite
`blueprint validate` et `blueprint changelog validate`. Pour un enfant
existant, simuler d'abord la mise à jour Copier et la conversion du journal.
Les grandes archives sont consultables par les requêtes ciblées.

### Attribuer une mineure ou un patch

Laisser `targets: []` pour une fonctionnalité sans release réservée. Passer
son état à `validated` une fois l’implémentation, les critères d’acceptation,
les tests et la documentation vérifiés. Consigner les fichiers dans
`documents` et `evidence`. Clore les tâches documentées et faire
approuver le candidat commité dans un rapport indépendant avec
`target_version: null`. Un lot demandant un audit global doit disposer
d’un rapport global approuvé.

~~~shell
blueprint release suggest --feature M001-F001 --feature M001-F002 --json
blueprint release prepare --version <version-proposée> --feature M001-F001 --feature M001-F002 --apply --ack approval
~~~

Ajouter `--kind patch` à la suggestion d’un lot de maintenance compatible.
Regrouper des fonctionnalités cohérentes d’un même jalon. La préparation
recalcule le numéro sous verrou et réserve un seul lot actif dans le registre.
Le contrôle du candidat numéroté suit ensuite la procédure de release. Les
documents de preuve restent liés à la fonctionnalité, et la publication
est attribuée après vérification des preuves Git.

### Réconcilier un déploiement ou une publication

`blueprint release reconcile --json` compare les données au premier parent
et aux tags locaux. `--version` ajoute les contrôles de qualification et
`--ack` transmet les attestations humaines déjà obtenues. Un tag seul
n’est pas une publication. Après avoir vérifié un déploiement, exécuter
`blueprint release record-deployment` avec la version, l’environnement et
la preuve. Omettre le SHA ou la date s’ils ne sont pas établis.

Une fois la publication autorisée et réalisée séparément, vérifier son URL
HTTPS et sa date sur le canal de livraison. Exécuter `blueprint release
record-publication` avec `--version`, `--date`, `--url` et les attestations
`--ack` requises. La CLI ne contacte pas le canal de publication :
l’opérateur atteste cette preuve. Elle vérifie le tag et rejoue les contrôles
sur le commit tagué, avec son verrou et sa politique Git. Pour un tag
antérieur à ce format, le contrôle du journal compare les marqueurs et
valide la source sans exiger les nouveaux titres. L’aperçu fournit les notes
sans modifier le projet. Avec `--apply`,
la commande fige le lot par le SHA du tag, rattache les fonctionnalités validées
et retire la cible publiée. Elle ne modifie pas la chronologie du journal
continu. Relancer avec la même preuve est sans effet.

Commiter la source et le journal généré ensemble après revue. Les vues de
roadmap sont calculées depuis le registre intégré et Git ; aucun numéro
futur ni état de tâche n’est ajouté à la roadmap par cette opération.

### Tracer les validations livrées

Pour une stable majeure ou mineure, `record-publication` compare les états
de la roadmap sur le premier parent, jusqu’au SHA tagué et depuis la dernière
publication majeure ou mineure pertinente. Une transition vers `validated`
ou `integrated` est retenue si l’état est toujours accepté au tag et si les
documents probants sont présents. Un nouvel état `tested`, une mention dans
un commit, une cible prévisionnelle et un déploiement ne sont pas des preuves
de validation. Un retour observé vers un état non accepté, puis vers un état
accepté, est une revalidation. Des transitions internes à une branche qui
ne sont pas observables au premier parent ne sont pas déduites.

Le registre fige le titre, le chemin, l’état, le parent, le SHA de la
transition et les références probantes. Le changelog et les notes rendent
uniquement les sections non vides. Les archives éditoriales sans tag et
preuve de publication sont signalées par `blueprint changelog normalize`.
Cette commande ne lit pas la roadmap de travail pour enrichir l’historique.

### Décrire la compatibilité

Ajouter `compatibility_notes` aux entrées ou à la fiche de release pour
signaler les changements de contrat (`contract`), interventions
(`manual_action`), dépréciations (`deprecation`) et ajouts de rétrocompatibilité
(`backward_compatibility`). Fournir une description et les références utiles.
Une rupture effective utilise 💥 et `!` ainsi que **BREAKING CHANGE**.
Pour chaque migration obligatoire, inscrire le chemin versionné des tests
exécutés dans `validation` et renseigner `verification.tools`,
`verification.tests_passed`, `verification.customizations_preserved` et
`verification.recovery_verified`. Documenter les risques résiduels et tester
les commandes sur un projet représentatif.
[Standard de changelog](../../code/template/.blueprint/instructions/git/changelog.md)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=67a046917362aaf2d8256ca6793033400407a05fa9856c5766595c97e9208b1f -->

## Tags

- [git](../tags/git.md)
- [changelog](../tags/changelog.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=6adf0ac1cbafba9a14bd289e6a7dd6e7007df67c3585430a85ea7703374c7439 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [git-standard — decisions](../decisions/git-standard.md) |
| Associé à | [DEC-010-versionnement-produit](../decisions/DEC-010-versionnement-produit.md) |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [roadmap](../design/roadmap.md) |
| Associé à | [bootstrap](bootstrap.md) |
| Associé à | [git-standard — guides](git-standard.md) |
| Associé à | [REF-002-cloture-de-la-v0-1](../reference/REF-002-cloture-de-la-v0-1.md) |

<!-- blueprint:relations:end -->
