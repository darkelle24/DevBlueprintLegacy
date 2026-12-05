# Roadmap et traçabilité documentaire

La roadmap est facultative. `blueprint roadmap add milestone` initialise une
roadmap si le projet l’adopte. Les chemins découlent de `project.yml`.
`config/roadmap.yml` contient la vision, l’inventaire et les cibles de versions ;
les définitions Markdown portent les états, objectifs, dépendances et critères.

## Identifier le périmètre et enregistrer la demande

1. Cherchez les éléments pertinents avec `blueprint doc search <termes>` et
   `blueprint roadmap show <ID>`. N’ouvrez pas toute la roadmap.
2. Avant l’implémentation, fournissez le texte original, expurgé des secrets et
   des données confidentielles inutiles : `blueprint roadmap record-prompt
   --input demande.md --title "Intitulé" --scope M001-F002 --apply --json`.
   Répétez `--scope` si nécessaire ou omettez-le si le rattachement reste à
   confirmer. Vérifiez le succès avant de continuer. Chaque rectification
   reçoit son propre document. Ajoutez `--related <ID>` si le lien est établi.
3. Un périmètre unique reçoit le texte intégral. Plusieurs fonctionnalités
   reçoivent des références vers une seule source, au jalon commun ou au
   projet. Aucun découpage sémantique ou résumé n’est lancé. Une sous-tâche ne
   reçoit un prompt propre que sur demande explicite ou avec `--origin delegation`
   et une référence à la demande parente.

Une relance avec les mêmes paramètres et le même contenu répare les références
manquantes. Utilisez `--operation-id` pour distinguer deux demandes identiques.
`blueprint roadmap context <ID> --purpose resume --json` résout les références
et retourne les preuves récentes sans lire tout le dépôt.

## Définitions, rapports et liens

Les dossiers des jalons et fonctionnalités portent un identifiant suivi d’une
description, par exemple `M001-socle/F002-reparation-des-liens/M001-F002.md`.
La CLI dérive la description du titre ou utilise `--short-description`.
Les descriptions comptent dix mots au maximum. Les sous-tâches conservent
leur dossier `subtasks/ST001`. Créez une définition
avec `blueprint roadmap add milestone|feature|subtask --title ... --objective ...
--criterion ... --apply`, et indiquez `--parent` lorsque nécessaire.
Les premiers identifiants disponibles au-delà des numéros existants sont attribués
sous le verrou du projet. Les références documentaires utilisent des IDs stables.

Les prompts, tests et audits occupent respectivement `prompts/`, `tests/` et
`audits/`. Les sous-tâches et leur parent partagent la numérotation par type.
Exemple : `M001-F002-T003-ST001-qualification.md`. Les dossiers se créent à
l’écriture ; ne fabriquez pas de preuves historiques ou de rapports vides.

Utilisez `blueprint roadmap create tests|audit --owner <ID> --title ...
--metadata-file resultats.yml --body-file rapport.md --apply`. Consultez
`blueprint roadmap schema <type>` pour les métadonnées et
`blueprint roadmap get <ID> --body` pour le document. Conservez les résultats
négatifs ; reliez les preuves et corrections aux demandes pertinentes.
`blueprint doc relations <ID>` calcule les relations inverses.
`blueprint doc sync --changed` recalcule les liens ; `blueprint roadmap validate`
contrôle la structure et les relations.

## Migrations et publications

Simulez `blueprint roadmap migrate-structure --json` avant `--apply`, puis
révisez `blueprint roadmap migration --retire-legacy --json`. Les sources
héritées sont conservées sous forme d’archives vérifiées avant suppression.
Les sources non reliées restent consultables au niveau du projet. Vérifiez les
informations sensibles avant application. Le plan de `blueprint update` recense
les documents hérités et préserve le code et les fichiers locaux non gérés.

Les cibles ne sont pas des preuves de publication. Les associations aux versions
résultent du registre et de l’historique Git. Pour une fonctionnalité sans
numéro, vérifiez l’acceptation, les preuves et les dépendances avant
`blueprint release suggest --feature <ID>`. Gardez `targets: []` avant allocation.
Consultez les [contrôles de publication](git/release.md).
