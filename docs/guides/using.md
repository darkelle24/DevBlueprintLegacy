---
schema_version: 1
id: GUIDE-001
type: guide
title: Créer et maintenir un projet DevBlueprint
status: implemented
summary: Parcours de création, configuration, validation et mise à jour.
tags: []
relations:
  - type: relates_to
    target: ARC-001
---

# Créer et maintenir un projet DevBlueprint

Suivez le [tutoriel de démarrage](GUIDE-012-premier-projet.md) pour installer
la CLI et obtenir un projet validé. Pour installer une roue locale approuvée,
utilisez `python -m pip install chemin/vers/devblueprint-1.0.0-py3-none-any.whl`
dans votre environnement virtuel. La roue embarque le template.
La CLI accepte `--json` et `--project <dossier>`, placé avant la commande.

## Projet et outils

~~~shell
blueprint init ExampleProject --type library --language csharp
cd ExampleProject
blueprint module list
blueprint setup --plan
blueprint setup
blueprint module status
blueprint doctor
blueprint validate --json
~~~

`shared` mutualise l'installation par versions exactes, empreintes, plateforme,
architecture et versions de Node/npm. `project` isole le dossier dans
`.local/`. `docker` construit la recette de Markdownlint. Markdownlint utilise Node.js et npm. Le registre se trouve sous
`%LOCALAPPDATA%/DevBlueprint` ou `${XDG_DATA_HOME:-~/.local/share}/devblueprint`.
Utilisez `DEVBLUEPRINT_HOME` avec un chemin absolu pour isoler le registre.
`uninstall` retire les références du clone, même après désactivation ou retrait
de Node/npm. Le cache partagé reste disponible.
`disable` retire un module facultatif du verrou et des plans. Markdownlint et Lychee sont requis pour le développement et la CI.

`validate` exécute les outils verrouillés et contrôle le changelog généré
lorsque le registre de releases est configuré. `validate --contracts-only`
saute ces contrôles et vérifie les contrats du projet. Lychee vérifie les
liens locaux et fragments dans les fichiers Markdown de la documentation,
des Skills communes, ainsi que dans les fichiers
d’orientation à la racine.
`config/modules/lychee.yml` peut activer le passage Internet avec
`online: true` et régler les exclusions avec `exclude_remote`.

L'ordre de résolution est module, préférences utilisateur, projet, local et
CLI. Le fichier utilisateur est `config/modules/markdownlint.yml` sous
`DEVBLUEPRINT_HOME` ou le stockage Windows, et
`${XDG_CONFIG_HOME:-~/.config}/devblueprint/modules/markdownlint.yml` sous Linux.
Dans le projet, utilisez `config/modules/markdownlint.yml` et
`.local/config/modules/markdownlint.yml`. Exemple à adapter au projet :

~~~yaml
schema_version: 1
values:
  rules:
    MD013: true
  globs: ["README.md", "docs/**/*.md"]
~~~

`blueprint module config markdownlint --set rules.MD013=false` affiche les
valeurs et leurs origines. `setup` et `module configure` écrivent un extrait sous
`.local/generated/`. `blueprint vscode plan` affiche les recommandations et les
tâches des modules actifs. `blueprint vscode export` génère un espace de travail
local qui les applique. Ouvrez le fichier indiqué dans VS Code. Relancez l'export
après avoir changé les modules ou leur configuration.

## Documents et instructions

~~~shell
blueprint agent instructions --agent codex
blueprint event simulate tests.completed
~~~

Suivez le [tutoriel documentaire](documentation.md#ajouter-et-relier-un-document)
pour créer, relier et vérifier des documents.

Les relations externes non vérifiables sont signalées comme avertissements.
Les discussions examinent les options, les décisions consignent les choix,
les designs décrivent le produit et l'architecture décrit son organisation.
La roadmap porte les exigences et changements. Les tests et le code
apportent les preuves. Les niveaux d'événements servent à inspecter les
politiques et à simuler leur sélection.

## Docker et publication

`blueprint docker plan --target ci` expose les modules et recettes applicables.
`blueprint docker prompt --agent codex` imprime une demande exploitable
hors ligne. Ajoutez explicitement une cible à `config/docker.yml` pour construire
et exécuter un test d'image avec `blueprint docker build` et
`blueprint docker test`. La cible définit `dockerfile`, `context`, `image` et
pour le test une liste `test` d'arguments. Ajoutez un fichier `.dockerignore`
adapté au contexte de construction.

Le modèle de publication GHCR utilise `docker/Dockerfile` avec la racine du
projet comme contexte. Pour l'activer, configurez `publication.enabled: true`
et la variable de dépôt GitHub `DEVBLUEPRINT_PUBLISH_IMAGES=true`. Il traite les
tags `v*` et les lancements manuels. Il produit les tags de version sémantique
et de commit selon la référence Git.

## Mise à jour

Créez un commit Git et partez d’un arbre de travail propre. Pour un projet
généré avec le template embarqué, installez une nouvelle CLI compatible,
puis examinez le plan avant de passer à l’application :

~~~shell
blueprint update --plan --json
blueprint update
git status --short
git diff
blueprint setup --plan
blueprint setup
blueprint validate
~~~

Pour un projet créé avec une référence Git locale, indiquez
`--template <checkout-local> --ref <tag-ou-commit>` à chaque `update`,
y compris à la prévisualisation. Le plan indique le commit Git qui sauvegarde
l’état initial et les chemins à modifier. En cas de conflit, comparez le
fichier du projet avec le rendu cible. Pour un fichier partagé, validez
votre fusion ou personnalisation dans Git et relancez avec
`--preserve <chemin>`. Pour un fichier géré par le
socle, résolvez le conflit en rétablissant le fichier d'origine ou en adoptant
le rendu cible dans Git. Vérifiez l'état Git avant d'intégrer le résultat.

`blueprint lock check` vérifie les versions et les fichiers de référence.
`blueprint lock refresh --plan` affiche les changements de verrou que le CLI
installé peut vérifier. Git permet de revoir ces changements avant intégration.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=cc5039dfc91601734a6d9bd347aa98382da7a5b0682ad8cbab582aef4d32349f -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [architecture](../architecture/architecture.md) |

<!-- blueprint:relations:end -->
