# Instructions du projet

Lisez `project.yml`. Trouvez les Skills avec `blueprint skill list`.

- **Deterministic-first** · Confiez les opérations fiables aux outils.
- **Skills-first** · Chargez les Skills à la demande.
- **Reuse-first** · Réutilisez les outils maintenus.
- **Generalist-first** · Combinez les Skills dans une session. Justifiez la délégation.
- **Capability-adaptive** · Ajustez l’autonomie aux capacités vérifiées et au risque.

Préservez les fichiers, secrets et autorisations. Revoyez le plan avant
`blueprint update`. Avant un commit, lisez la [convention Git](.blueprint/instructions/git/commit.md).

L’agent développeur transmet ses modifications, ses tests et sa documentation.
Un agent distinct réalise les commits demandés, puis lance la maintenance une
seule fois à la fin de la session. Le supérieur autorise le push.

Sous Windows, utilisez PowerShell et Docker Desktop pour Linux ou l’isolation.
N’invoquez jamais WSL dans la sandbox. Suivez les
[règles d’exécution et de nettoyage](.blueprint/instructions/execution.md).

Exécutez `blueprint validate`. Le [README](README.md) indique le bootstrap.

Avant toute implémentation significative, enregistrez la demande originale
expurgée avec `blueprint roadmap record-prompt` après avoir identifié son
périmètre. Consultez les [instructions de la roadmap](.blueprint/instructions/roadmap.md).
