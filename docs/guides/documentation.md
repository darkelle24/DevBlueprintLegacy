---
schema_version: 1
id: GUIDE-005
type: guide
title: Tags, relations et navigation documentaire
status: implemented
summary: Rechercher les documents, entretenir les pages thématiques et vérifier la synchronisation.
tags: [documentation, ai-agents]
relations:
  - {type: relates_to, target: ARC-001}
  - {type: implements, target: DEC-004}
---

# Tags, relations et navigation documentaire

## Réparer les références de fichiers

Dans une session Git, la commande `blueprint git after-commit` traite les
références une fois le dernier couple de commits enregistré. Pour une
réparation indépendante de la session, utilisez les commandes suivantes.

~~~shell
blueprint docs links repair --changed --apply
blueprint docs links check --changed --staged
~~~

La réparation agit sur le worktree. L’indexation reste une opération Git
explicite. Sans `--apply` (ou avec `--dry-run`), elle prévisualise les corrections.
`--json` donne les fichiers concernés et `--details` liste tous les problèmes.

| Situation | Commande |
| --- | --- |
| Oubli après le commit | `blueprint docs links repair --commit HEAD --apply` |
| Commit identifié | `blueprint docs links repair --commit <SHA> --apply` |
| Merge, comparaison au second parent | `blueprint docs links repair --commit HEAD --parent 2 --apply` |
| Déplacement explicite | `blueprint docs links repair --move <ancien> <nouveau> --apply` |
| Suppression avec remplacement | `blueprint docs links repair --delete <ancien> --replacement <nouveau> --apply` |
| Lot explicite | `blueprint docs links repair --batch <operations.json> --apply` |
| Audit ou maintenance historique | `blueprint docs links repair --all --dry-run` |

La comparaison avec un commit ne remonte pas tout l’historique. La réparation
globale recherche les renommages exacts dans Git à la demande. Pour un lien
documentaire supprimé, elle peut conserver la dernière révision vérifiée si
l’origine Git et le fragment sont reconnus. Elle ne modifie pas les prompts
originaux, les audits et les archives protégés. Les liens Markdown, certains
wikiliens explicites et certains champs YAML/JSON sont pris en charge ; les
chemins Python dont le contexte d’exécution est inconnu sont signalés sans
être modifiés. Le réseau d’identifiants et les sections générées restent
maintenus séparément par `blueprint doc sync`.

## Normaliser des noms

Les nouveaux dossiers de roadmap combinent l’identifiant stable et une
description en minuscules, sans accent et limitée à dix mots. La commande
`blueprint roadmap add` dérive la description du titre. Utilisez
`--short-description` pour fournir une description plus courte. Le nom
existant reste utilisable quand le titre évolue.

~~~shell
blueprint docs naming check --json
blueprint docs naming repair --all --dry-run --json
blueprint docs naming repair --all --apply --json
~~~

`--changed` et `--commit <SHA>` réduisent le périmètre. La normalisation met
en majuscules les préfixes documentaires reconnus, répare les chemins puis
régénère les sections protégées et les vues du changelog. Un conflit de noms
ou d’identifiants bloque l’application. Les liens générés portent le nom réel
du fichier cible sans extension. Le YAML conserve les identifiants canoniques.

Pour sélectionner explicitement un renommage de casse sous Windows, retirez
l’ancienne graphie de l’index avec `git update-index --force-remove -- <ancien>`,
puis ajoutez la nouvelle avec `git -c core.ignorecase=false add -- <nouveau>`.
Vérifiez les chemins dans `git diff --cached --name-status --find-renames`.

## Ajouter et relier un document

Depuis la racine d’un projet DevBlueprint, créez un document de référence
et un guide qui y renvoie. Prévisualisez le premier fichier puis créez les
deux documents :

~~~sh
blueprint doc new reference "Contrat public" --summary "Décrire les garanties de l’API" --plan
blueprint doc new reference "Contrat public" --summary "Décrire les garanties de l’API"
blueprint doc new guide "Utiliser le client" --summary "Faire un premier appel à l’API"
~~~

Chaque création affiche le chemin du fichier et son ID. Remplacez les
sections vides par vos explications. Dans le guide, remplacez les lignes
`tags: []` et `relations: []` de l’en-tête YAML par ces lignes. Remplacez
`REF-001` si la référence créée porte un autre ID. Si le projet possède
déjà des tags adaptés, retrouvez-les avec `blueprint tag list`.

~~~yaml
tags: [api]
relations:
  - type: relates_to
    target: REF-001
~~~

Vérifiez les fichiers annoncés par l’aperçu, puis générez les liens :

~~~sh
blueprint doc sync --plan --details
blueprint doc sync
blueprint doc validate
blueprint doc backlinks REF-001
blueprint tag show api
~~~

Le guide contient maintenant un lien vers la référence. La page
`docs/tags/api.md` liste le guide. La commande `doc backlinks` retrouve
le guide depuis la référence. Utilisez l’ID réellement attribué dans
cette commande aussi. Relisez le diff avant de versionner les documents.

## Trouver les documents utiles

Commencez par les titres, les résumés et les chemins. Ouvrez seulement les
documents qui répondent à la question. Une relation proche dans le graphe
indique un lien déclaré. Sa pertinence dépend de la tâche et de la preuve
consultée.

~~~shell
blueprint tag list
blueprint tag show changelog --limit 10
blueprint doc find DEC-003
blueprint doc search "git changelog" --limit 5
blueprint doc search --tag git --type guide --status implemented
blueprint doc search "premier parent" --content
blueprint doc context --tag changelog --limit 5 --depth 1
blueprint doc graph GUIDE-004 --depth 2 --direction outgoing --limit 10 --json
blueprint doc relations GUIDE-004
blueprint doc backlinks DEC-003
blueprint doc show DEC-003
~~~

La recherche exige tous les mots, sans distinction de casse, dans l'ID, le
titre, le résumé, le type, le statut et les tags. Activez `--content`
pour inclure le Markdown et combinez `--relation` et `--target` pour filtrer
les relations sortantes. Les sélections proposent
dix résultats par défaut. La profondeur maximale est de vingt et le nombre
de résultats est compris entre un et cinq cents. Le contexte ajoute la
raison de chaque sélection et parcourt les relations dans les deux sens.
Utilisez `--direction` et `--relation` pour limiter le parcours.
Les parcours ignorent les archives sauf demande avec `--include-archived`.
Un ID demandé directement reste accessible. Seule la commande `doc show`
retourne le contenu Markdown intégral.

## Gérer les tags et les relations

Réutilisez un tag existant, avec un nom en kebab-case minuscule. Ajoutez-le au
champ `tags` du document. Le champ `relations` contient des objets `type`
et `target`. Les types disponibles sont `relates_to`, `depends_on`,
`supersedes`, `implements` et `validates`. Le champ `project`
facultatif réserve une cible dans un autre projet.

~~~yaml
tags: [git, changelog]
relations:
  - {type: relates_to, target: DEC-003}
~~~

Renseignez `documentation.external_projects` dans `project.yml` pour associer
un ID externe à une URL HTTPS exacte et publique. La résolution est locale,
sans appel réseau. Une cible non déclarée reste un avertissement, ou devient
bloquante avec `documentation.strict_external: true`.

~~~yaml
documentation:
  external_projects:
    projet-voisin:
      ARC-001: https://example.org/docs/architecture
~~~

La synchronisation crée `docs/tags/<nom>.md` si nécessaire. Renseignez le
titre, le résumé et la description de la fiche selon vos besoins. Vous
pouvez ajouter des liens Markdown manuels vers d'autres fiches en dehors du
bloc généré. Une fiche vide peut être créée à l'avance avec
`blueprint tag create <nom> --plan` puis `blueprint tag create <nom>`.
`blueprint tag unused` signale les fiches à examiner.

Pour remplacer un tag, commencez par comparer les deux fiches, repérer les
documents et les liens manuels qui le référencent et examiner le diff prévu.
Créez la nouvelle fiche ou réutilisez la destination existante. Reportez les
descriptions utiles avant de remplacer les entrées YAML et les liens
manuels. Synchronisez, validez et relisez le diff. Vous pouvez conserver
l'ancienne fiche ou la retirer après vérification des liens. Cette
procédure préserve l'identité et le contenu des fiches conservées.

## Synchroniser et valider

~~~shell
blueprint doc sync --dry-run
blueprint doc sync
blueprint doc sync --changed
blueprint doc sync --check
blueprint doc validate --json
blueprint doc index --check
~~~

`doc sync-links` et `tag sync` utilisent le même service que `doc sync`, puis
actualisent `<artifacts>/documentation/index.json` et `validation.json`.
`doc index` régénère uniquement ces fichiers à partir d'un réseau
synchronisé. Les deux JSON sont facultatifs pour la validation d'un clone
propre. Si l'un est présent, la validation contrôle les deux.
`doc index --check` exige les deux fichiers.
La navigation relit le YAML courant. Si un outil externe consomme le JSON,
exécutez `doc index --check` pour vérifier sa fraîcheur.

`--changed` rescane les métadonnées, recalcule les dépendances et relit les
fichiers. Il évite de retraiter les blocs dont les octets et le résultat
attendu correspondent au cache local. Sans cache exploitable, il fait une
synchronisation complète. Le cache est régénérable et ignoré par Git.
`--dry-run` affiche le plan et `--check` échoue sur une dérive. Les deux modes
laissent les fichiers en place. Ajoutez `--details` pour tous les chemins.

Le texte entre les marqueurs `blueprint:tags`, `blueprint:relations`,
`blueprint:backlinks` et `blueprint:tag-index` est réservé à la CLI.
Activez les backlinks Markdown avec `documentation.markdown_backlinks: true`.
Si la validation indique un
bloc endommagé, récupérez le bloc généré depuis Git ou, après avoir extrait
les ajouts manuels, videz le bloc et gardez une seule paire de marqueurs.
Relancez la synchronisation. Un changement de nom ou de chemin d'un
document appelle aussi une synchronisation. Son ID reste identique.

Pour masquer les résumés dans les fiches de tags, définissez
`documentation.tag_summaries: false` dans `project.yml`. Les résumés
restent disponibles dans l'index et les commandes de navigation.
`documentation.tag_index_limit` borne chaque fiche à 100 documents
par défaut. Les requêtes CLI peuvent accéder aux résultats supplémentaires.

La CI utilise les modes en lecture seule. Pour un contrôle Git facultatif,
ajoutez `blueprint doc sync --check` à un hook de projet existant et
déclenchez-le seulement lorsque la documentation est concernée. Le contrôle
lit le répertoire de travail. Vérifiez le diff indexé si vous préparez un
commit partiel. La synchronisation se lance explicitement hors du hook.

## Utiliser Obsidian, GitHub et VS Code

Ouvrez le dossier documentaire comme coffre Obsidian pour visualiser ses
fiches et relations. Les propriétés YAML `tags` sont des listes. Les fiches
Markdown apparaissent comme des notes reliées. Le graphe local et les
backlinks reprennent les liens internes. Les types de relations sont
consultables dans le tableau et le JSON. Si Obsidian réécrit des liens
générés après un déplacement, restaurez ces blocs depuis Git avant de
relancer la synchronisation. Pour un coffre partagé, préférez des noms de
fichiers simples et des tags contenant au moins une lettre.
[Liens internes](https://obsidian.md/help/links)
[Graphe](https://obsidian.md/help/plugins/graph)
[Tags](https://obsidian.md/help/tags)

GitHub et VS Code peuvent suivre les mêmes liens relatifs. Les projets
existants peuvent prévisualiser les tâches communes avec
`blueprint vscode documentation --plan` et les ajouter avec
`blueprint vscode documentation`. La fusion conserve les tâches et
commentaires locaux et signale un libellé déjà personnalisé.

Graphify et les futurs outils peuvent consommer l'index JSON et les liens
Markdown. Un adaptateur Graphify et une intégration Obsidian avancée
restent à évaluer.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=6f432fab155f45c811697f60b48e184110af682a21d16aa6e018cd59715316d8 -->

## Tags

- [documentation](../tags/documentation.md)
- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=399bd62852f04ffa7d0bfcada01fc94cd1a9b214529e6b2e71da60a53b4154c8 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [architecture](../architecture/architecture.md) |
| Implémente | [documentation — decisions](../decisions/documentation.md) |

<!-- blueprint:relations:end -->
