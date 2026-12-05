---
name: blueprint-changelog
description: Documenter les changements, les contrats et les migrations dans le changelog DevBlueprint.
---

# Tenir le changelog DevBlueprint

En session, l’agent responsable appelle `blueprint git session changelog --input
<fichier.json> --json` et commite immédiatement les fichiers indiqués.
Pour documenter un commit hors session, utilisez `blueprint changelog record
--input <fichier.json> --commit <SHA>`. Fournissez `summary`
et `changes` (objets `type`, `description`, `scopes` facultatifs). Ajoutez
`references`, `migrations`, `compatibility` ou `version_summary` au besoin.
Pour les références, fournissez les chemins depuis la racine, avec les
ancres utiles. La CLI valide, classe et formate les liens.
Ne fournissez ni Markdown ni métadonnées Git. Si `ok` vaut `true`, ne relancez
pas la génération. Sinon, corrigez les champs de `issues` et réessayez.

Pour un vrai merge, prévisualisez avec `blueprint changelog merge --source
<branche> --target <cible> --compact --json`, puis finalisez avec `--commit
<SHA> --apply --compact --json`. Ne résumez pas de nouveau les entrées intégrées.

Pour normaliser références, navigation et traçabilité, utilisez `blueprint
changelog normalize --dry-run --json`, puis `--apply` après contrôle. Ajoutez
`--details` seulement si le diff est utile. Ne réécrivez pas à la main les
ancres, les références ni les associations de publication.

Pour adopter le mode continu, reprendre une opération ou traiter une rupture,
consultez le [standard](../../../.blueprint/instructions/git/changelog.md).
