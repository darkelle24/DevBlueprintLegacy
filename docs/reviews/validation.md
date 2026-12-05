---
schema_version: 1
id: REV-001
type: review
title: Validation initiale de DevBlueprint 0.1.0
status: implemented
summary: Périmètre, preuves de validation et limites de la version initiale.
tags: []
relations:
  - type: validates
    target: ARC-001
created_on: 2026-11-29
evidence:
  - code/tests/integration/test_updates.py
  - code/tests/modules/test_markdownlint.py
  - code/tests/docker/test_docker.py
  - code/development/check_wheel.py
---

# Validation initiale de DevBlueprint 0.1.0

Ce rapport conserve les résultats et empreintes de la version stable 0.1.0.
Les chemins de reproduction reflètent l'arborescence auto-hébergée actuelle.
Les essais du candidat 0.1.1 figurent dans le
[rapport d'auto-hébergement](self-hosting.md).

## Périmètre

La CLI, la roue et le sdist embarquent un socle indépendant de Resolver et
HexGameGodot. Le template Copier contient l'intégralité du catalogue installable,
dix schémas, sept modèles documentaires, les configurations de développement
et le modèle GHCR désactivé par défaut. Markdownlint CLI2 0.24.2 fonctionne
avec une configuration à cinq couches et des installations verrouillées.
La CLI pilote la distribution, les validations, les modules, les mises à jour,
l'export VS Code et les cibles Docker. Reportez-vous au guide pour le parcours
d'installation et d'utilisation.

## Revue indépendante

Deux réviseurs Elephant Goldfish en contexte séparé ont comparé le cahier des
charges, l'architecture, le code et les tests. La revue a identifié un JSON
VS Code invalide, la possibilité de réattribuer la propriété d'un fichier
de contrôle et une désinscription qui dépendait du runtime de Markdownlint.
Les corrections couvrent les deux fichiers VS Code, les invariants du manifeste
et la désinscription par clone. La revue a aussi conduit à préciser les
garanties de l'application Git et à identifier le moteur Linux utilisé par
les installations Docker.

## Vérifications de distribution et d’intégration

- La suite complète depuis la roue finale a réussi ses 35 tests sous Windows
  x64, Python 3.12.16, Node.js 26.13.1 et npm 10.9.0. Les tests npm et Docker
  réels étaient activés.
- La suite Linux en conteneur, sous Python 3.11.2 et Node.js 22.16.0, a réussi
  ses 34 tests, avec le test Docker écarté de cette exécution. Le test npm
  s'est connecté au registre officiel.
- La génération depuis la roue installée a vérifié le script `blueprint`,
  la présence des fichiers Copier et l'absence de bytecode, de dépendances npm et
  d'outils internes dans les projets générés.
- Le projet de démonstration créé depuis la roue a exécuté `module list`,
  `module enable markdownlint`, `setup`, `module doctor markdownlint`, `validate`,
  `docker plan`, `docker prompt` et `status`.
- `actionlint 1.7.12` a validé le workflow CI principal et le workflow GHCR du
  template. Les validations ont été locales et la publication est désactivée
  dans le projet généré.
- Docker Desktop 4.33.1 et BuildKit 0.15.0 ont construit la recette sur
  Linux amd64. Markdownlint 0.24.2 a vérifié un fichier Markdown avec
  l'utilisateur `node`, sans réseau et avec un système de fichiers en lecture seule.
- Le registre a réutilisé la même installation npm entre deux clones qui
  appliquaient des règles différentes. La désactivation et la désinscription
  du premier clone ont laissé le second opérationnel.
- Un projet jetable a installé Markdownlint en mode `project`, puis a supprimé
  correctement sa copie privée avec `module uninstall` après désactivation.
- `code/development/new_module.py` a produit un brouillon dont le manifeste
  satisfait le contrat de module. Les documents internes passent le contrôle
  des métadonnées, identifiants et relations.

## Artefacts

| Fichier produit | Empreinte SHA-256 |
| --- | --- |
| `devblueprint-0.1.0-py3-none-any.whl` | `cc3d0f84f7e4b7d978d7a09d62f5ad038fdb582532428cdaa32361619acd3ae1` |
| `devblueprint-0.1.0.tar.gz` | `2e1bdbf72818538d3e7e3d4b19b4c81ed82fb048493a4c9b7c5e62da9bda5bfd` |

## Limites

Les politiques d'événements sont déclaratives et simulables. Les cibles Codex
et Hermes sélectionnent des instructions et des prompts. L'intégration runtime
aux agents, OpenSpec et les autres modules sont reportés. Les changements
d'actifs d'un module activé sont refusés par la mise à jour V0.1. Les recettes
applicatives restent sous la responsabilité du projet. L'image Node de
référence est verrouillée par digest et les dépendances Debian du constructeur
sont résolues à la construction. Une mise à jour interrompue brutalement peut
demander une restauration à partir du commit Git indiqué dans le rapport.
La matrice restante comprend Python 3.13 et 3.14, ARM64 et l'exécution des
workflows sur GitHub Actions.

## Reproduction

Installez `python -m pip install ".[test]"` dans un environnement virtuel.
`python -m pytest -m "not network and not docker"` exécute les tests locaux
sans dépendre du réseau ni d'un moteur Docker. Pour lancer la suite complète,
définissez `DEVBLUEPRINT_TEST_NETWORK=1` et `DEVBLUEPRINT_TEST_DOCKER=1`,
puis exécutez `python -m pytest`. Cette exécution demande Node.js, npm, un
moteur Docker Linux et l'accès aux registres publics. Exécutez ensuite
`python -m build` et `python code/development/check_wheel.py`.

Les versions de test 0.1.0 et 0.1.1 sont des commits Git de fixtures. La CLI,
Git et Copier fonctionnent réellement sur ces deux révisions. Les scénarios
d'échec et de coexistence d'autres versions simulent l'installateur. La
matrice CI couvre Windows et Linux de Python 3.11 à 3.14 et un job Docker Linux.

Pour rejouer les mises à jour, exécutez
`python -m pytest code/tests/integration/test_updates.py`. Les tests vérifient le
plan et l'application, le refus d'un arbre Git modifié, les conflits de contenu
et de chemin, la préservation explicite d'un fichier partagé et le contrôle
de la propriété du fichier de version. La vérification statique des workflows
a utilisé `actionlint -shellcheck= -pyflakes= .github/workflows/ci.yml code/template/.github/workflows/publish-images.yml`.

Le cahier des charges valide la distribution de tout le catalogue fonctionnel.
Les autres choix techniques pris sans validation humaine distincte sont
consignés dans le [journal des décisions](../decisions/decisions.md).

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=367413eb24dc4de729e583db749a7f14937aa9ca0df3d1b0dfa0feeeeb7f1eb9 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [architecture](../architecture/architecture.md) |

<!-- blueprint:relations:end -->
