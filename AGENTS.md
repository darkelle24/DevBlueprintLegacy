# Instructions du projet

Lisez `project.yml` pour les chemins, cibles et modules. Utilisez
`blueprint skill list` et `blueprint agent instructions --agent <runtime>`.

- **Deterministic-first** · Utilisez les outils pour les opérations fiables.
- **Skills-first** · Chargez les compétences et références selon la tâche.
- **Reuse-first** · Cherchez les outils existants et maintenus.
- **Generalist-first** · Combinez les Skills dans une session et justifiez toute délégation.
- **Capability-adaptive** · Ajustez l’autonomie aux capacités vérifiées et au risque.

Préservez le travail en cours, les secrets et les autorisations. Le socle
`.blueprint/` évolue par mise à jour explicite. Lisez [code/AGENTS.md](code/AGENTS.md)
avant de modifier le produit, son template ou ses tests.
Avant un commit, consultez la [convention Git](.blueprint/instructions/git/commit.md).

L’agent développeur livre ses modifications, ses tests et sa documentation à
l’agent supérieur. Un agent distinct réalise les commits à la demande et
pilote la maintenance de fin de session. Le supérieur autorise le push.

Sous Windows, utilisez PowerShell et les outils natifs, puis Docker Desktop
pour les besoins Linux ou d’isolation. N’invoquez jamais WSL directement
depuis la sandbox Windows. Appliquez les
[règles d’exécution](.blueprint/instructions/execution.md) et nettoyez les ressources créées.

Utilisez `blueprint validate` pour valider le projet. En cas de panne de la CLI,
suivez le [guide de bootstrap](docs/guides/bootstrap.md).

Avant toute implémentation significative, enregistrez la demande originale
expurgée avec `blueprint roadmap record-prompt` après avoir identifié son
périmètre. Consultez les [instructions de la roadmap](.blueprint/instructions/roadmap.md).
