---
schema_version: 1
id: GUIDE-002
type: guide
title: Bootstrap et auto-mise à jour de DevBlueprint
status: implemented
summary: Reconstruction de la CLI et mise à jour du socle depuis un checkout isolé.
tags: []
relations:
  - type: relates_to
    target: ARC-001
  - type: relates_to
    target: DEC-002
---

# Bootstrap et auto-mise à jour de DevBlueprint

## Reconstruire la CLI

Depuis la racine du checkout, utilisez un Python 3.11 à 3.14 et Git.
Créez un environnement neuf à partir du code et de `code/template/`, même si la
CLI sur le PATH ou les fichiers racine sous `.blueprint/` sont endommagés.

~~~powershell
python -m venv .local/recovery
.\.local\recovery\Scripts\python.exe -m pip install ".[test]"
.\.local\recovery\Scripts\blueprint.exe --version
.\.local\recovery\Scripts\python.exe -m pytest -m "not network and not docker"
~~~

Sous Linux, utilisez `.local/recovery/bin/python` et
`.local/recovery/bin/blueprint`. Choisissez un autre nom de dossier si
`.local/recovery` existe déjà et que son environnement est suspect. La
construction de la roue et du sdist se lance depuis la racine avec le
Python de cet environnement et l’option `-m build`. Les dépendances Python
doivent être accessibles depuis l’index configuré ou un cache
préalablement alimenté.

La copie de référence sous `.blueprint/`, ses réponses et son verrou se
restaurent depuis un commit connu du projet. Un diagnostic éventuel se fait
avec le chemin complet de la CLI reconstruite. Pour examiner le contenu de
référence sans modifier le dépôt, générez un nouveau projet dans `.local/`
avec la roue stable. Restaurez uniquement les fichiers du socle dont le diff
a été revu. Les réponses, la référence de mise à jour et la version doivent
correspondre à la même installation.

## Tester une évolution du template

Le dépôt utilise le socle 1.0.0. Pour tester une migration, conservez la
roue compatible avec le socle source et la roue candidate dans deux
contextes séparés. Utilisez une CLI compatible avec le chemin
`code/template/` lors de la mise à jour.

Une fois le changement du template commité, pointez la CLI candidate vers
le checkout local et le commit retenu. Depuis la racine de DevBlueprint,
créez le dossier parent `.local/` si nécessaire, puis générez un projet
jetable avec `blueprint init .local/template-check --template . --ref <commit>`.
Validez ses contrats avec `blueprint --project .local/template-check validate --contracts-only`
et relisez l’inventaire affiché à la création. Testez la migration avec
`python -m pytest code/tests/integration/test_self_hosting.py` avant de
mettre à jour votre propre dépôt.

## Transition du socle 0.1.2 vers 1.0.0

Vérifiez le socle en place avec la CLI 0.1.2. Préparez la CLI 1.0.0
dans un environnement distinct. Utilisez-la depuis un clone Git propre
et choisissez un commit de template approuvé.

Pour un projet enfant, indiquez le chemin du checkout DevBlueprint qui
contient le commit retenu. `--template .` ne s’applique que lorsque le
projet à migrer est le dépôt DevBlueprint lui-même.

~~~shell
blueprint update --template <checkout-devblueprint> --ref <commit> --plan
blueprint update --template <checkout-devblueprint> --ref <commit>
blueprint validate
~~~

La CLI 1.0.0 accepte le verrou source 0.1.2 lors de cette migration.
Le socle 1.0.0 accepte les CLI 1.x. Relisez le plan et ses conflits avant
l’application. Vérifiez le verrou, les fichiers de projet et la borne Git
de sauvegarde. En cas d’échec, contrôlez la restauration avant de reprendre.
Pour le dépôt auto-hébergé, réalisez l’adoption après intégration du template
candidat et vérifiez les fichiers partagés propres au dépôt.

### Vérifications sous Windows

La roue candidate `1.0.0` a servi à la simulation et à la mise à jour
d’une copie du dépôt auto-hébergé. Les tests d’intégration ont vérifié
le passage de `0.1.2` à `1.0.0`, le refus d’une CLI incompatible,
la préservation d’une roadmap et d’un registre personnalisés et
l’absence de création d’une roadmap chez un enfant qui ne l’a pas adoptée.
L’essai de reprise a été rejoué sous Windows avec Python 3.13 et la
CLI 1.0.0 construite depuis `23c41e64a865d9b8834639e9f128f9de3c9371e5`.
La copie jetable et le template étaient au commit
`fa9fdd2d1cdcd927271a34328c92777667a2a03a`, dans l’historique de `main`.
Le processus a été arrêté après la première écriture dans le projet.
Une nouvelle tentative a refusé l’arbre modifié. La restauration au
`git_backup` du plan, puis la relance de la mise à jour, ont conservé les
réglages VS Code et les workflows Git personnalisés. `blueprint validate
--contracts-only` a réussi après la reprise. Le verrou, les réponses
Copier et la base d’empreintes obtenus sont identiques à ceux de `main`
au commit `23c41e64a865d9b8834639e9f128f9de3c9371e5`. Cet essai ne
qualifie pas les plateformes hors Windows.

Après une interruption, comparez `git status --short` au plan de mise à
jour. Restaurez uniquement les fichiers suivis touchés par la migration
avec `git restore --source <git_backup> --worktree -- <chemins>`. Retirez
uniquement les fichiers non suivis ajoutés par la migration. Ne supprimez
pas les modifications sans rapport. Vérifiez que l’arbre est propre,
rejouez le plan et appliquez la mise à jour.

## Appliquer sur une branche de maintenance

Depuis une branche ou un worktree Git propre consacré à la mise à jour,
exécutez avec la CLI candidate les commandes suivantes. Choisissez
explicitement le commit de template testé. Si le dépôt vient d'être initialisé,
enregistrez d'abord un commit qui identifie le contenu à sauvegarder.

~~~shell
blueprint update --template . --ref <commit> --plan
blueprint update --template . --ref <commit>
git diff --check
git diff
blueprint validate
~~~

Consultez le commit de sauvegarde et le plan avant d'appliquer. En cas de
conflit sur un fichier partagé, examinez la personnalisation et utilisez
`--preserve <chemin>` pour conserver la version que vous avez commitée.
`AGENTS.md` contient les règles propres au dépôt auto-hébergé. Conservez-le
avec `--preserve AGENTS.md` si la mise à jour signale ce conflit.
L'application respecte la propriété du dépôt et conserve `code/`, y compris
le template qui sert à construire la CLI suivante. Il n'y a aucun
déclenchement depuis l'installation, les tests ou la CI.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=ad8e1bb42976cf0388d51e87d52d883aaa5d06ac53c037a44fc84e054e46e3c7 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [self-hosting — decisions](../decisions/self-hosting.md) |

<!-- blueprint:relations:end -->
