---
schema_version: 1
id: GUIDE-004
type: guide
title: Commits Gitmoji, changelog, audits et releases
status: implemented
summary: Préparer un commit, documenter les changements et contrôler un candidat de release.
tags: [git, changelog, release]
relations:
  - type: relates_to
    target: DEC-003
---

# Commits Gitmoji, changelog, audits et releases

## Conventions et hooks Git

Utilisez `<gitmoji> <type>(<scope>): <description>` avec un caractère Unicode.
La politique combine `.blueprint/git/defaults.yml` et `config/git.yml`.
`types` remplace le mapping complet. Ajoutez `custom_gitmojis` pour déclarer
un nouveau glyphe et associez son nom à un type. Consultez le catalogue
distribué sous `.blueprint/git/gitmojis.json`. Le symbole 🐳 pour `build` est
une extension DevBlueprint. Avec `multiple_scopes: true`, une virgule sépare
les scopes dans un même commit. La langue guide la rédaction et la revue.

Pour une rupture, ajoutez `!` après le type ou le scope ou un pied
`BREAKING CHANGE: ...` après une ligne vide. Ajoutez également le pied
la référence documentaire pertinente dans le changelog. Le mode
`merge: native` accepte les sujets usuels de Git pour un vrai merge.
Les exceptions automatiques associent un courriel d'auteur exact à des
sujets précis. Activez-les seulement avec une politique d'identité Git.

~~~shell
blueprint git status
blueprint git commit-message --type feat --scope cli --description "Add coverage"
blueprint git validate --message-file message.txt
blueprint git validate --base SHA_AVANT --head SHA_APRES
blueprint git hooks install --plan
blueprint git hooks install
blueprint git hooks uninstall
blueprint git hooks install --pre-push
~~~

Ajoutez `--conventional` pour exporter sans préfixe Gitmoji. Activez la
CLI dans le PATH avant d'utiliser le hook. Si le projet gère déjà le hook
ou `core.hooksPath`, insérez
`blueprint git validate --hook --message-file "$1"` dans son hook existant.
Les worktrees partagent leur répertoire Git d'administration. Une option de
nettoyage ponctuelle de Git reste soumise au contrôle CI du message final.

## Sessions de commit

L’agent développeur transmet ses changements et ses preuves. Un agent distinct
ouvre la session et sélectionne chaque lot Git. La session mémorise sa borne
initiale, sa branche et le nombre prévu de commits fonctionnels dans les
métadonnées Git locales du worktree.

1. Utilisez `blueprint git session start --count N`.
2. Pour chaque lot, sélectionnez ses fichiers puis lancez
   `blueprint git before-commit --message-file message.txt`. Créez le commit
   fonctionnel, puis appelez `blueprint git session changelog --input changement.json`.
   Créez immédiatement le commit de changelog avec les chemins et le message
   fournis. Pour un merge, la commande utilise la consolidation existante
   avec `blueprint git session changelog`.
3. Lancez `blueprint git after-commit` après le dernier couple de commits.
   La CLI cible un commit fonctionnel ou parcourt le dépôt pour plusieurs.
   Elle prépare la maintenance dans une copie temporaire de l’état Git puis
   reporte uniquement les modifications dérivées. Créez le commit terminal
   si le rapport indique `maintenance-required`.
4. Lancez `blueprint git before-push` et transmettez les SHA au supérieur pour
   examen et autorisation. La commande contrôle l’état commité.

`blueprint git session status` retrouve le lot en cours.
`blueprint git session finish` est un alias de fin de session.
Utilisez `blueprint git after-commit --dry-run` pour prévisualiser et
`--verbose` pour afficher le détail. Après une interruption, reprenez à
l’étape indiquée dans l’état de session. Le changelog continu doit être adopté
au préalable pour générer les entrées par session.

Pour les renommages de casse, retirez les chemins du champ `index_removals`
avec `git update-index --force-remove --`, puis indexez leurs nouvelles
graphies avec `git -c core.ignorecase=false add --`.

Pour rendre les sessions obligatoires dans l’historique publié, configurez
`changelog.session_start_after` dans `config/git.yml` avec le SHA complet
du dernier commit historique sur la branche d’adoption. Les règles de
couverture historiques restent applicables jusqu’à cette borne.

Si une réorganisation de commits existants est demandée, vérifiez d’abord
leurs références distantes et les branches locales qui les utilisent. Pour des
commits exclusivement locaux, conservez une branche de sauvegarde et vérifiez
l’index et le worktree avant la réorganisation. Les nouveaux commits
fonctionnels obtiennent de nouvelles associations de changelog et une
maintenance de fin de session sur leurs SHA réels.

## Rattrapage, revue et traçabilité

Si votre projet génère `CHANGELOG.md` à partir de `releases.yml`, suivez le
[parcours du registre structuré](GUIDE-010-gestion-des-versions.md#source-structurée-et-rattrapage)
pour mettre à jour le journal. Les exemples d’édition du Markdown ci-dessous
concernent le mode sans registre.

En mode continu, après `git commit`, utilisez `blueprint changelog record
--input changement.json --json` pour documenter `HEAD`. Le titre Git qualifié
est déjà dans le commit : ne le répétez pas dans le JSON. La commande dérive
les versions, dates et liens et écrit le registre et sa vue. En cas d’échec
après le commit, corrigez le JSON et relancez avec `--commit <SHA>`.
Le flux reste en deux temps : Git fixe d’abord le SHA ; un commit distinct
`docs(changelog)` réservé aux fichiers du journal rattache ensuite les preuves.
Une commande qui combine ces opérations ne supprimerait pas ce décalage et
devrait gérer l’index, les hooks et la reprise ; elle n’est pas introduite ici.

La couverture locale suit le premier parent de la branche courante. Dans
le journal continu, un vrai merge compte une fois : ses entrées sources
sont regroupées avec les SHA d’origine, sans appel à un modèle.
Le squash compte une fois et le rebase conserve une entrée par commit
effectivement intégré. `changelog.start_after` exclut la borne et le passé
du contrôle. Conservez l'historique éditorial sous `<!-- blueprint:end -->`.
Un clone shallow exige l'historique complet. En cas de divergence, examinez
les SHA et les bornes avant de reprendre le rattrapage. La date inscrite dans
l'entrée est celle du commit Git. Les événements push fournissent leurs bornes.

### Classer et migrer les références

Dans le JSON de `record`, indiquez les chemins depuis la racine dans
`references` et `migrations`. Conservez l’ancre utile et encodez un
`#` qui appartient au nom du fichier en `%23`. La CLI produit les liens
relatifs, utilise le véritable nom du fichier sans son extension et ajoute le dossier
parent lorsque plusieurs fichiers portent le même nom. Le classement
utilise les métadonnées documentaires reconnues, puis l’emplacement, le
nom du fichier et enfin la catégorie « Autres références ».
Dans la roadmap native, les définitions de jalon et de fonctionnalité
ont leurs propres catégories. Les prompts, audits, rapports de tests,
conceptions et spécifications sont classés selon leur rôle dans le
dossier. Les propositions, tâches et spécifications OpenSpec historiques
sont classées avec les spécifications. Les fichiers `design.md` de ces
archives rejoignent la conception.

~~~shell
blueprint changelog normalize --dry-run --json
blueprint changelog normalize --apply --json
blueprint changelog validate
~~~

Ajoutez `--details` pour le diff. `normalize-references` reste disponible
pour ne traiter que la présentation et conserver toutes les destinations.
`normalize` redirige une référence supprimée uniquement si un import natif
unique reproduit le blob Git original et si le fragment est encore valide.
Les rubriques ambiguës et les liens sans correspondance restent signalés.
Le registre conserve les entrées originales, les intitulés personnalisés et
la présentation par empreinte. Sans registre, la normalisation ne reconstruit
pas la navigation ni les publications ; documentez la correction dans Git
avec le trailer `Changelog-Correction`.

`blueprint changelog index --json` fournit `reference_details` par SHA, avec
le chemin, le nom, la catégorie et les identifiants documentaires disponibles.
Il expose aussi `reference_redirects` et `roadmap_publications`, joints à
`versions` par numéro de version pour la date et le SHA de publication.

En mode continu, les flèches ciblent les ancres natives des titres `Version …`
après normalisation. Aucun sommaire Markdown n’est généré. Deux périodes qui produisent la même
ancre reçoivent des titres distincts. Les ancres HTML à points restent des
alias pour les anciens liens. Les archives éditoriales non attestées ne sont
pas assimilées à des périodes de publication.

Après une transition majeure, le journal principal garde la génération déclarée
au bout de la chaîne de premier parent. Les générations précédentes se trouvent
dans `changelog/CHANGELOG-V<n>.md`. Le fichier `changelog/index.json` dérive du
registre canonique et localise les périodes : l’archivage n’atteste ni une
qualification ni une publication.

Pour migrer un journal continu, prévisualisez les fichiers concernés avec
`blueprint changelog generate --json`, puis appliquez avec `--apply` et lancez
`blueprint changelog validate`. Versionnez ensemble le journal, ses archives,
l’index et les éventuelles références documentaires que la génération a déplacées.

### Intégrer une branche documentée

Prévisualiser depuis des refs locales à jour, puis intégrer en gardant les
deux parents. La prévisualisation est sans écriture.

~~~shell
blueprint changelog merge --source feature/example --target main --compact --json
git merge --no-ff feature/example
blueprint changelog merge --commit HEAD --apply --compact --json
~~~

Si Git signale un conflit sur le Markdown généré, garder le côté cible.
Résoudre les autres conflits, notamment toute modification des preuves de
release dans le registre. Après le merge Git, la CLI relit le registre des
parents et rattache les entrées par SHA, même si la branche source a été
supprimée. Enregistrer ensemble le registre et la vue générée
dans un commit `docs(changelog)`. En cas d’interruption, relancer la même
commande ; le registre et le journal sont des fichiers du projet, pas des
refs Git. Si la consolidation signale une modification manuelle non résolue,
examiner la différence avant de relancer. Si un fichier intégré diffère de
la source, même sans conflit signalé par Git, la consolidation automatique
s’arrête : les descriptions des parents ne suffisent pas à attester le résultat.
Retirer `--compact` pour obtenir le détail, notamment les lignes et leurs origines.

Pour un merge réalisé sur GitHub ou Forgejo, le crochet local ne s’exécute
pas. Prévoir un checkout du résultat et une branche de finalisation selon
la protection en place. La CI valide la documentation des PR et signale
la consolidation manquante après intégration ; elle ne pousse rien.
Les détails propres à la résolution de conflits nécessitent une revue :
le regroupement ne déduit pas d’effet net et ne résume pas le diff du merge.

~~~shell
blueprint changelog status --json
blueprint changelog scan --json
blueprint changelog diff SHA
blueprint changelog prompt --limit 10
blueprint changelog draft --from SHA --limit 5
blueprint changelog review-prompt --version 1.2.0 --agent hermes
blueprint changelog validate
~~~

Le prompt et le brouillon fournissent des SHA et des commandes d'inspection.
Préservez l'ordre décroissant des entrées. La revue peut sélectionner
`--from` et `--through`, deux bornes inclusives, et `--limit` limite le lot.
La revue compare le texte aux vrais diffs et vérifie les omissions. Le
validateur contrôle exclusivement les propriétés déterministes.

~~~markdown
<!-- blueprint:commit SHA_COMPLET -->
### ✨ feat(cli): Ajouter un contrôle de couverture

Date : 2026-11-29
Commit : `a8f42d1`

#### Résumé

La CLI compare les entrées structurées aux commits du premier parent.

#### ✨ Fonctionnalités

- ✨ feat(cli, changelog), ⚡ perf(git): Indexer les SHA pour détecter les entrées
  manquantes en un seul parcours.

#### Références et traçabilité

- [Spécification](openspec/specs/git-standard/spec.md)
~~~

Liez le SHA abrégé à l’URL canonique si l’origine GitHub est reconnue.
Le glyphe de catégorie doit figurer dans au moins une qualification du point.
Utilisez `#### Compatibilité et migration` pour décrire les ruptures.
Ajoutez les liens vérifiés vers audits, roadmap, tâches, spécifications et
documents de la roadmap. Conservez les liens vers les preuves historiques.
La CLI vérifie les cibles et ancres locales. La revue vérifie leur pertinence.

Copier conserve la politique et le changelog d'un projet existant. Le mode
`legacy` maintient le format antérieur. Pour passer à
`changelog.entry_format: detailed`, enrichissez les entrées couvertes avec
leurs résumés et qualifications en conservant SHA, ordre, liens et archives.
Validez le résultat dans une copie ou une branche de maintenance.

Un commit `docs(changelog)` ou un merge autorisé modifiant exclusivement
le changelog peut être exempté. Justifiez toute correction d'une entrée
existante avec un pied `Changelog-Correction: motif` après une ligne vide.
La suppression de marqueurs SHA ou l'altération de l'historique éditorial
retire l'exemption même avec ce pied. Restaurez les entrées affectées et
documentez le commit destructeur. Le code, la configuration ou d'autres
changements mêlés au journal exigent une entrée.

## Version du produit

Configurez `version.format` et `version.path`. TOML et JSON requièrent une
`key` pointée. Pour csproj, l'élément par défaut est `Version`. Le format
`pattern` attend une expression à un groupe capturant la version, par exemple
`^config/version="([^"]+)"$` pour Godot. Les fichiers synchronisés se déclarent
sous `version.secondary`. La lecture se fait dans les arbres Git, et la version
du produit reste distincte des versions du socle, de la CLI et des outils.

Un changement de version reçoit une règle Markdown `---` après le marqueur
SHA, suivie de `## 🔖 VERSION X` et de
`**Changement de version : A → X**`. Ajoutez `### Résumé de la version` avec
un à cinq points qualifiés couvrant la période indiquée dans le prompt.
Décrivez aussi les changements du commit qui porte le nouveau numéro.
Le marqueur représente une transition Git. Le canal de release établit
le statut de publication.

## Audit et préparation de release

~~~shell
blueprint audit prompt --scope release --version 1.2.0 --agent codex
blueprint audit status --version 1.2.0 --json
blueprint audit validate --version 1.2.0
blueprint audit correction-prompt REV-001
blueprint release prompt --version 1.2.0
blueprint release plan
blueprint release check --version 1.2.0 --ack tests --ack migrations --ack notes --ack approval
blueprint release check --ack tests --ack migrations --ack notes --ack approval
~~~

Effectuez l'audit dans une session indépendante avant le changement de
version. Placez le rapport sous le répertoire `reviews/` de la documentation.
Il porte un ID REV, le type `review`, les preuves et `extensions.audit`
conforme à `audit.schema.json`. La date de création correspond à la date
d'audit. Le rapport indique le SHA, les versions, le périmètre, le réviseur,
la méthode, les résultats, les limites et le verdict. Distinguez les tests
exécutés, simulés et seulement configurés.

Corrigez les P0 et P1 avant de poursuivre. `release.block_p2` peut étendre
ce blocage aux P2. Conservez chaque rapport finalisé et liez le contre-audit
par `relations` et `supersedes`. Le contre-audit atteste les anomalies
résolues dans `resolves`, au format `REV-001#IDENTIFIANT`.

Le contrôle préalable exige un audit suivi dans Git pour la cible, de
périmètre global ou release, puis l'accord humain. Après accord, changez
uniquement les valeurs de version dans les sources déclarées. La validation
finale accepte ensuite les ajouts de rapports valides, la maintenance
admissible du journal et le changement dédié de version. Une modification
du code invalide la preuve. L'identité du réviseur et l'authenticité de
l'audit relèvent de la procédure humaine du projet.

Attestez les vérifications et l'accord avec `--ack` après les avoir obtenus.
Ajoutez `--ack roadmap` si une roadmap est configurée. La commande contrôle
également la branche, la propreté de Git, le tag local suggéré, la cohérence
des sources et les preuves documentaires de la roadmap. La création du tag et la
publication requièrent des décisions distinctes.

## VS Code et CI

Le réglage expérimental `github.copilot.chat.commitMessageGeneration.instructions`
pointe vers `.blueprint/instructions/git/commit.md`. Pour tester la génération,
ouvrez VS Code avec Copilot connecté, indexez un changement jetable, générez
le message dans le panneau Git et validez-le avec la CLI.
[Documentation VS Code](https://code.visualstudio.com/docs/agents/reference/ai-settings)

Pour ajouter les contributions aux projets existants, conservez leurs
fichiers partagés si Copier signale un conflit, puis exécutez
`blueprint vscode git --plan` et `blueprint vscode git`. La fusion préserve
les réglages, tâches, entrées et commentaires JSONC personnalisés. Un
identifiant personnalisé portant le même nom qu'une contribution est signalé.

Les workflows enfants exigent une source de confiance épinglée dans
`DEVBLUEPRINT_REQUIREMENT`. Le contrôle de PR utilise la CLI et le contrat
de la base. Il valide le titre si `validate_pr_title` est actif. Protégez le
workflow par les règles de revue du dépôt. La vérification du push traite
les bornes GitHub `before` et `after` et lit le journal de `after`.
Elle publie un rapport JSON et un prompt Markdown. Activez
`changelog.blocking_push` pour bloquer les pushes incomplets. Une release
exige toujours une couverture complète. Un déclenchement manuel vérifie
la branche principale. Le workflow manuel `release-check.yml` produit le
rapport de préparation avec des attestations explicites de l'opérateur.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=7b4767e4c797648c1f64de2e3f975cba189248c18148af2e3bd046ce8142f5d5 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [git-standard — decisions](../decisions/git-standard.md) |

<!-- blueprint:relations:end -->

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=67a046917362aaf2d8256ca6793033400407a05fa9856c5766595c97e9208b1f -->

## Tags

- [git](../tags/git.md)
- [changelog](../tags/changelog.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->
