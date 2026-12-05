# Messages de commit DevBlueprint

Un agent distinct du développeur ouvre la session et contrôle les fichiers
indexés avec `blueprint git before-commit`. Le hook DevBlueprint en vérifie
aussi la catégorie et le périmètre. Chaque commit fonctionnel est suivi
immédiatement du commit de changelog préparé par `blueprint git session changelog`.
Le responsable lance `blueprint git after-commit` après le dernier couple et
crée au besoin le commit terminal suggéré. Le supérieur examine le résultat de
`blueprint git before-push` avant d’autoriser la publication.

Examine les changements indexés, puis lis `config/git.yml` et les valeurs par défaut
de `.blueprint/git/defaults.yml`. Utilise un Gitmoji Unicode du catalogue
`.blueprint/git/gitmojis.json` associé au type choisi.

Rédige `<gitmoji> <type>(<scope>): <description>` dans la langue du projet.
Applique les règles du scope. Si le projet autorise plusieurs scopes, sépare-les
par des virgules. Décris le changement de façon concise. Indique
une rupture avec `!` ou un pied de message `BREAKING CHANGE: …`. Ajoute la
référence documentaire pertinente dans le changelog.

Regroupe les modifications en unités cohérentes. Sépare les sujets sans rapport.
Préserve les travaux existants et vérifie l'absence de secrets dans les changements.
Par exemple, `✨ feat(cli): add a coverage report` décrit une fonctionnalité,
et `🐛 fix(windows): preserve paths containing spaces` décrit une correction.
Valide avec `blueprint git validate --message-file <fichier>`. Vérifie les règles
de release et obtiens les autorisations nécessaires pour publier.

## Ruptures de compatibilité

Pour une rupture effective, utiliser 💥 avec le type et les scopes habituels
et le marqueur `!`, par exemple `💥 feat(config, modules)!: modifier le contrat`.
Le validateur reconnaît aussi le trailer `BREAKING CHANGE:`. Le projet
peut activer le contrôle via `breaking_gitmoji: true` dans `config/git.yml`.
Dans un dépôt existant, `breaking_gitmoji_after` fixe le SHA de la dernière
révision historique avant adoption. Les nouveaux projets activent la règle.
Une anomalie Gitmoji historique déjà intégrée peut être consignée sous
`historical_gitmoji_mismatches` par SHA explicite. Ce champ couvre uniquement
l’association du type et du Gitmoji du commit concerné.
