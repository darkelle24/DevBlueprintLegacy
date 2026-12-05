---
schema_version: 1
id: DEC-002
type: decision
title: Développer DevBlueprint sur un socle installé et versionné
status: implemented
summary: Séparation entre le dépôt consommateur, sa CLI et la source Copier.
tags: []
relations:
  - type: relates_to
    target: DEC-001
---

# Développer DevBlueprint sur un socle installé et versionné

Le dépôt principal consomme le socle 0.1.0. L'installation racine a été
générée avec la roue stable et utilise les mêmes réponses Copier, manifeste,
contrats, registre et verrou que les projets enfants. Le projet choisit
Markdownlint comme module actif et versionne sa propre configuration.

La CLI, le SDK, les tests, les outils et les migrations mécaniques résident
sous `code/`. Le prochain template et le package évoluent en 0.1.1.
`code/template/` est la seule source distribuée. Les déclarations de build,
Copier et distribution demeurent à la racine pour conserver le point d'entrée
des outils. Le moteur d'archive accepte `template/` dans les anciens commits
approuvés, puis sélectionne uniquement le sous-dossier déclaré par le commit.

La reconstruction de la CLI utilise Python, les dépendances de build et la
source sous `code/`. L'application d'une évolution du socle exige un choix
explicite de commit, un projet de validation jetable et une revue du plan
sur une branche de maintenance. Les tests réalisent l'application sur une
copie temporaire et vérifient l'intégralité de `code/` après la mise à jour.

La séparation entre installation et source répond à l'exigence
d'auto-hébergement. Le maintien temporaire de la racine en 0.1.0, le passage
du candidat en 0.1.1 et la compatibilité avec les anciens chemins sont les
choix d'implémentation retenus.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=f3ac38cb28f597ac2711571dcc306d0275bb446cda8e7e01d1567af5774a3c55 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [decisions](decisions.md) |

<!-- blueprint:relations:end -->
