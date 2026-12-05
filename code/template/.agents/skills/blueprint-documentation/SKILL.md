---
name: blueprint-documentation
description: Créer et retrouver les documents DevBlueprint, choisir des tags et des relations, puis synchroniser et valider le réseau Markdown.
---

# Documentation DevBlueprint

Pour trouver un point d’entrée, utilisez `blueprint doc find <ID>`,
`blueprint doc search <mot>` ou `blueprint tag show <tag> --limit 10`.
Explorez les relations avec `blueprint doc relations <ID>`,
`blueprint doc backlinks <ID>` ou `blueprint doc context <ID> --depth 1`.
Ouvrez seulement les chemins nécessaires.

## Réparer les références

Dans une session Git, `blueprint git after-commit` applique les réparations
en fin de session. Pour une réparation manuelle ciblée, utilisez
`blueprint docs links repair --changed --apply`, `--commit HEAD` ou
`--commit <SHA>`. Les modes `--move`, `--delete` et `--batch` traitent les
opérations explicites. `--all` convient aux audits et aux recherches historiques.
Utilisez `blueprint docs naming repair --all --dry-run` avant d’appliquer
une normalisation générale. Les références suivent les noms corrigés.

Créez une page avec `blueprint doc new <type> <titre> --summary <résumé>`.
Choisissez des tags existants et déclarez les relations YAML par ID.
Rédigez le contenu, les descriptions et les justifications. Confiez les
liens, les fiches manquantes, les index et les backlinks à la CLI.

Après un changement du réseau documentaire, exécutez `blueprint doc sync`, puis
`blueprint doc validate`. En lecture seule, utilisez
`blueprint doc sync --check`. Consultez `--json` si le résumé de commande
ne suffit pas. Les règles de rédaction et de réparation figurent dans
[`.blueprint/instructions/documentation.md`](../../../.blueprint/instructions/documentation.md).
