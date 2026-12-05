---
schema_version: 1
id: GUIDE-012
type: guide
title: Créer et valider un premier projet
status: implemented
summary: Installer la CLI, générer un projet et réussir sa première validation.
tags: [automation]
relations:
  - {type: relates_to, target: GUIDE-001}
  - {type: relates_to, target: GUIDE-005}
created_on: '2026-12-03'
---

# Créer et valider un premier projet

## Prérequis

Installez Python 3.11 à 3.14 et Git. Pour installer les outils de validation,
prévoyez aussi Node.js 22.20 ou supérieur, npm 9 ou supérieur et un accès au
registre npm et à la distribution GitHub de Lychee lors du premier
téléchargement.

## Installer la CLI

Depuis la racine d’un checkout de DevBlueprint, créez un environnement
Python et installez la CLI avec le template inclus.

Sous Windows (PowerShell) :

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
$env:PATH = "$(Join-Path $PWD.Path '.venv\Scripts');$env:PATH"
blueprint --version
~~~

Sous Linux :

~~~sh
python -m venv .venv
.venv/bin/python -m pip install .
export PATH="$(pwd)/.venv/bin:$PATH"
blueprint --version
~~~

Le chemin ajouté reste valable dans ce terminal après un changement de dossier.

## Générer et contrôler le projet

Choisissez un nom de dossier disponible à côté du checkout DevBlueprint.
L’aperçu indique les fichiers prévus. La création initialise Git sur
`main` et génère notamment `project.yml` et `.blueprint/`.

~~~sh
blueprint init ../ExampleProject --type library --language python --plan
blueprint init ../ExampleProject --type library --language python
cd ../ExampleProject
blueprint validate --contracts-only
~~~

Le dernier contrôle vérifie les contrats du projet, indépendamment de
l’installation des outils de validation.

## Installer les outils et lancer la validation complète

~~~sh
blueprint setup --plan
blueprint setup
blueprint module status
blueprint validate
~~~

Lychee contrôle les liens locaux, Markdownlint vérifie le Markdown et
La roadmap vérifie les définitions et leurs relations. Une validation réussie
affiche `ok  yes`. Si un outil est indisponible, lancez `blueprint doctor`,
corrigez le prérequis signalé, puis relancez `blueprint setup`.

Pour poursuivre, essayez le [tutoriel documentaire](documentation.md#ajouter-et-relier-un-document).
Consultez le [guide utilisateur](using.md) pour configurer ou mettre à jour
le projet. La première mise à jour nécessite un commit Git et un arbre de
travail propre.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=cffdf4f475e9bff3ca5cfbba27bddda5ad18748dafb8a984d9afb247995edc7f -->

## Tags

- [automation](../tags/automation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=dec2396da3af803abd6cd24f10cfedfbf369b19c927430a1607c42d0d0871d68 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [using](using.md) |
| Associé à | [documentation — guides](documentation.md) |

<!-- blueprint:relations:end -->
