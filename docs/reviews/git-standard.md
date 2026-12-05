---
schema_version: 1
id: REV-003
type: review
title: Validation du standard Git, changelog et release
status: implemented
summary: Tests de la CLI, des hooks, des historiques Git, de la distribution et des workflows.
tags: [git, changelog, release]
relations:
  - type: validates
    target: DEC-003
evidence:
  - code/tests/integration/test_git_standard.py
  - code/tests/integration/test_updates.py
  - code/template/.github/workflows/git-standard.yml
  - openspec/specs/git-standard/spec.md
---

# Validation du standard Git, changelog et release

## Livré

Le candidat 0.1.2 stabilise la V0.1. Le standard Git appartient au cœur et
n'exige aucune clé d'API IA. Les projets enfants reçoivent le schéma
`git.schema.json`, la configuration `config/git.yml`, les valeurs par défaut et
le catalogue Unicode, les instructions de commit, le prompt de rattrapage,
le workflow générique, les réglages de génération et six tâches VS Code.
`CHANGELOG.md` reçoit une amorce à la création. La mise à jour conserve le
changelog personnalisé. Le socle racine 0.1.2 a été adopté à partir d'un plan
vérifié sur une copie Git. Les réglages propres au dépôt ont été préservés puis
complétés par la fusion ciblée. Les anciennes notes 0.1.0 et 0.1.1 sont
conservées comme historique éditorial.

Les commandes disponibles sont `git validate`, `git commit-message`,
`git hooks install`, `git hooks uninstall`, `git ci`,
`changelog status`, `changelog scan`, `changelog prompt`,
`changelog validate`, `changelog diff`, `release plan`, `release check`
et `vscode git`. Le guide détaille les arguments et codes de retour.
Les commandes de contrôle sont en lecture seule. L'installation de hooks,
la fusion VS Code et la production des fichiers CI sont explicites.

## Résultats

- Windows x64, Python 3.12.16. Les **57 tests** depuis la roue 0.1.2
  ont réussi, notamment les vrais hooks Git, le clone shallow, npm et Docker.
- Linux en conteneur, Python 3.11.2. Les **56 tests** sélectionnés
  ont réussi, dont les vrais hooks Git et npm. Le cas Docker était exclu
  de cette suite.
- Les scénarios utilisent des dépôts Git temporaires avec push simulé par ses
  métadonnées, merge classique, squash, rebase, maintenance, divergence et
  changement de version. Le contrôle des mises à jour compare octet pour
  octet un changelog enfant avec des notes précédentes.
- Le projet enfant local `.local/git-standard-demo` a produit un scan de
  quatre commits manquants et un prompt. Après examen du diff et rédaction du
  changelog, il restait zéro commit à documenter. Un merge conventionnel de
  rattrapage a été exempté. La release proposait `v1.1.0` sans création de tag.
- Actionlint a contrôlé les workflows distribués et racine. OpenSpec 2.2.0
  a validé la spécification `git-standard` en mode strict. La roue embarque
  61 fichiers Copier attendus, vérifiés par le contrôleur de distribution.
- L'image Docker `devblueprint:0.1.2` a été construite et testée localement.
  Markdownlint a validé les 20 documents du dépôt sélectionnés par le projet.

| Artefact | SHA-256 |
| --- | --- |
| `devblueprint-0.1.2-py3-none-any.whl` | `e8bc44d98e3960ccdbfbf08792400f6032fef3bce2bc1db91f43d731e11ceb95` |
| `devblueprint-0.1.2.tar.gz` | `a3970900660769465145cba7823db870075e28df68675089e224c38ca366ee59` |

## Revue et décisions

Deux réviseurs Elephant Goldfish ont audité les règles, l'historique, la
distribution, les rapports et la CI. Le contrôle de PR utilise désormais
le code et la politique de sa base. Les artefacts viennent d'un répertoire
neuf et contiennent uniquement les deux fichiers générés. Le contrôle de titre
accepte la politique OpenSpec obligatoire sans exiger un pied dans le titre.
Un marqueur de fin termine les entrées et les fusions de maintenance
conventionnelles peuvent être exemptées selon le diff. Les corrections du
hook, de la fusion VS Code et de la préservation Copier ont été vérifiées.

Le [journal des décisions](../decisions/git-standard.md) décrit le choix
Python, le premier parent, le périmètre de l'exemption et le statut de CI.
Il documente aussi 🐳 comme extension DevBlueprint du catalogue officiel
épinglé. Le passage manuel au candidat 0.1.2 et ces détails de mise en œuvre
n'ont pas fait l'objet d'une approbation humaine distincte.

## Limites

Le générateur Copilot est expérimental. La configuration et sa fusion ont
été testées, et le [guide Git](../guides/git-standard.md) décrit la
vérification manuelle de la génération. Les prompts Codex et Hermes ont été
générés hors ligne. La qualité d'une rédaction par modèle relève d'une
revue humaine. Une organisation doit protéger le workflow de validation par
ses propres règles de dépôt. Ce workflow n'a pas été exécuté sur GitHub.
Les enfants ont besoin d'une source d'installation approuvée pour la CLI.

Le dépôt principal est encore sans premier commit. Le contrôle local voit un
périmètre historique vide. La démonstration couvre la préparation de release
sur un enfant, avec des preuves distinctes. Aucune publication ni création de
tag n'a été déclenchée. git-cliff, Release Please et la rédaction automatique
par IA restent des options futures. Les événements ajoutés sont déclaratifs.

## Reproduire

```shell
python -m pip install ".[test]"
blueprint validate
blueprint git validate
blueprint changelog status
python -m pytest code/tests/integration/test_git_standard.py
python -m pytest code/tests/integration/test_updates.py
python -m build
python code/development/check_wheel.py
openspec validate git-standard --type spec --strict
```

Pour la suite complète, définir `DEVBLUEPRINT_TEST_NETWORK=1` et
`DEVBLUEPRINT_TEST_DOCKER=1` avec npm et Docker disponibles, puis lancer
`python -m pytest`. Les tests de hook nécessitent un shell Git fonctionnel.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=16ca52d9377c389d2c8e870acf5ad029694908b4e5c1816555e20563c8f61f07 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [git-standard — decisions](../decisions/git-standard.md) |

<!-- blueprint:relations:end -->

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=67a046917362aaf2d8256ca6793033400407a05fa9856c5766595c97e9208b1f -->

## Tags

- [git](../tags/git.md)
- [changelog](../tags/changelog.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->
