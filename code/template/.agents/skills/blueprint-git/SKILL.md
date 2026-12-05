---
name: blueprint-git
description: Préparer des commits, contrôler Gitmoji et tenir le changelog DevBlueprint.
---

# Préparer des commits, contrôler Gitmoji et tenir le changelog DevBlueprint

Consultez les [conventions de commit](../../../.blueprint/instructions/git/commit.md)
et le [guide du changelog](../../../.blueprint/instructions/git/changelog.md)
selon la tâche. Utilisez `blueprint git validate` et `blueprint changelog status`
pour obtenir les preuves mécaniques avant de rédiger.

Un agent distinct de l’agent développeur ouvre une session avec
`blueprint git session start --count N`. Pour chaque lot, sélectionnez
les fichiers concernés, exécutez `blueprint git before-commit` et créez
le commit fonctionnel. Appelez `blueprint git session changelog --input
<fichier.json>`, puis commitez immédiatement les fichiers indiqués avec
le message proposé.

Après le dernier couple, lancez une fois `blueprint git after-commit`.
Si le rapport demande un commit de maintenance, utilisez les chemins et le
message indiqués. Lancez `blueprint git before-push` et transmettez les SHA
au supérieur, qui décide de la publication.

Pour une rupture effective, appliquez 💥, le marqueur `!` et la mention **BREAKING CHANGE** dans le changelog.

Conservez le type et les scopes décrivant le changement. Appliquez en
priorité 💥 au sujet d’un commit incompatible. Pour documenter les
changements de contrat, migrations et dépréciations, utilisez aussi la
[Skill Changelog](../blueprint-changelog/SKILL.md).
