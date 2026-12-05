---
schema_version: 1
id: DES-110
type: design
title: Cycle de développement natif
status: proposed
summary: Dossiers de fonctionnalité, reprise et transition hors OpenSpec.
tags:
- automation
- ai-agents
- release
relations:
- type: relates_to
  target: DES-001
- type: relates_to
  target: DES-109
- type: relates_to
  target: ARC-001
- type: relates_to
  target: DEC-005
- type: relates_to
  target: M002
- type: relates_to
  target: M003
- type: relates_to
  target: M004
- type: relates_to
  target: M005
created_on: '2026-12-04'
---

# Cycle de développement natif

## Audit de l’existant

La roadmap est facultative et appartient au projet. Son manifeste contrôle les
identifiants, dépendances, états et cibles. `roadmap prompt` produit déjà un
contexte dérivé, et `doc sync` construit vues et liens. Ces services ne tiennent
pas le journal des demandes, ne conservent pas le prompt de travail et ne
distinguent pas l’état local de celui disponible sur un autre ordinateur.

| Surface | Dépendance actuelle | Transition |
| --- | --- | --- |
| Planification et vues | `changes` résout propositions actives et archives dans `roadmap.py` et `release_manager.py`. | Garder les références héritées et les lier à des identités natives, sans double saisie. |
| Spécifications et tâches | OpenSpec porte propositions, deltas, tâches et archives ; le workflow `feature` valide via son module. | Dossier de fonctionnalité et spécifications courantes ; contrôle mécanique des tâches et deltas par le SDK. |
| Installation et agents | Catalogue, manifestes, verrous, `setup`, commande `path`, configuration des runtimes et Skills gérés. | Découpler le workflow natif. Après migration et qualification, retirer le module et ses fichiers distribués, sans option de réactivation. |
| Validation et CI | `validate` passe par le registre des modules ; les jobs l’appellent après `setup`. Le validateur OpenSpec lit également les projets enfants concernés. | Remplacer les contrôles actifs, puis prouver la CI native sans binaire OpenSpec. |
| Git et changelog | Politique Git, trailers, sources de prompts et liens vers les changements ; le changelog valide et consolide les entrées par SHA. | Ajouter les références natives résolues par ID, enregistrer les alias de migration et conserver les anciens liens. |
| Qualification et preuves | Release Manager réunit les références du lot et vérifie les tâches OpenSpec et les preuves du candidat exact ; audits et notes les citent aussi. | Brancher une source native de preuves, sans contourner l’audit ou les contraintes des candidats historiques. |
| Distribution | Le template embarque le module, ses schémas, instructions et verrou. Les documents et la configuration propres aux enfants leur appartiennent. | Simuler avant toute migration, conserver les personnalisations et offrir un retour arrière. |

Les suites existantes éprouvent l’archivage, la préservation Copier et les
publications exactes. Le moteur universel de tests déjà planifié fournit à
terme l’exécution et la preuve ; le cycle natif n’en crée pas un deuxième.

## Sources de vérité et organisation progressive

Sous le dossier documentaire du projet : `roadmap/Mxx/Mxx.md` et
`roadmap/Mxx/Fyy/Fyy.md`. L’ID complet `Mxx-Fyy` reste canonique ; un ID court
n’est acceptable que si sa résolution est non ambiguë. Garder `config/roadmap.yml`
comme autorité des identifiants, états, cibles et dépendances durant la transition.
Le Markdown de définition précise exigences, limites et acceptation sans
recopier ces métadonnées. Une éventuelle migration des métadonnées vers les
frontmatters doit retirer leur saisie ancienne, pas établir deux autorités.

| Document | Rôle |
| --- | --- |
| `REQUESTS.md` | Journal append-only de demandes datées et identifiées ; texte conservé après expurgation, rectification par nouvel événement. |
| `PROMPT.md` | Consigne courante consolidée ; révisions dans Git, décisions de périmètre tracées dans la définition. |
| `DESIGN.md` | Choix techniques et alternatives à la demande. |
| `PROGRESS.md` | Tâches ouvertes, terminées, blocages et checkpoints, sans pourcentage inventé. |
| `TESTS.md` | Références de campagne, SHA, environnement, commandes, écarts et statuts distincts. |
| `AUDIT.md` | Conclusions, sévérités et corrections liées aux constats initiaux, conservés. |

Créer uniquement les documents utiles. Les dossiers de jalon synthétisent les
preuves et exigences transversales par référence ; ils ne recopient pas chaque
rapport. `docs/specifications/` décrit le comportement de la révision courante.
Chaque fonctionnalité porte ses deltas (ajout, modification, suppression,
dépréciation, remplacement). Appliquer les changements de spécification avec
le code associé ; conserver l’historique des fonctionnalités déjà intégrées.

## Parcours et reprise

`roadmap context ID --purpose start|resume` est le premier parcours en lecture
seule. Il résout l’ID dans le manifeste et ne renvoie que le contexte utile :
définition et prompt au démarrage, prompt et progression pour la reprise.
Absence et troncature sont explicites ; aucun dossier n’est créé à la lecture.
La référence historique à OpenSpec est conservée lorsque le projet en a une.

Les étapes suivantes ajoutent saisie structurée et commandes à portée unique
pour demandes, checkpoints, preuves et clôture. Choisir la branche et le
worktree sans en déduire une autorisation de commit ou de push. Un checkpoint
distingue modifications locales, HEAD et état connu sur la ref de suivi ; sans
preuve de synchronisation fraîche, ne pas annoncer un transfert effectif. Les
agents reçoivent uniquement les champs et artefacts utiles à la prochaine action.

Les écritures devront être validées, verrouillées et atomiques. Fusionner les
entrées indépendantes par ID, dédupliquer seulement les copies identiques et
remonter les contradictions de périmètre ou de spécification à l’opérateur.
Ne pas exiger Paperclip ni aucun orchestrateur. Les Skills distribuent le
parcours et ses limites ; le SDK réalise opérations, filtres et agrégations.

## Contrats documentaires v1

Les commandes `roadmap create`, `set`, `get`, `export` et `schema` utilisent
les en-têtes YAML des Markdown du réseau documentaire. La CLI utilise les
modèles `.blueprint/templates/lifecycle/` et valide les métadonnées contre
`lifecycle-v1.schema.json`. Un export v1 omet le corps ; `get --body` le lit
explicitement. Les archives, demandes et campagnes sont consultables par ID
même après déplacement dans le chemin documentaire. Les collections utilisent
des suffixes aléatoires pour éviter une séquence partagée entre branches.

La migration adopte les identifiants canoniques `Mxxx` et `Mxxx-Fyyy`.
Les identifiants historiques `Mxx` et `Mxx-Fyy` restent résolus dans
les consultations et les contrôles du registre de publication.
Le statut du document porte sa maturité éditoriale. Le bloc `planning` des
définitions Markdown porte l’état de livraison, les cibles et les dépendances.
Le manifeste indexe ces définitions et définit les versions cibles.
Une campagne de tests `draft` ne prouve pas une exécution. Le schéma impose
une révision et des références à une campagne `active`, mais ne lance pas
les tests et n’atteste pas lui-même l’origine des résultats.

## Qualification et bascule

M02 pose dossiers, contexte, demandes et spécifications ; M03 qualifie la
reprise intermachine et les agents ; M04 raccorde preuves, politiques et
releases ; M05 simule, importe et vérifie avant de supprimer OpenSpec.
Les portes natives distinguent développement terminé, validation, intégration
Git et publication attestée. Les dérogations restent motivées et autorisées.

La migration devra produire un inventaire et un rapport de correspondance
avant écriture. Préserver propositions, tâches, deltas, archives, références
et révisions d’origine ; laisser les correspondances ambiguës à arbitrer.
La mise à jour Copier archive automatiquement les sources lorsqu’elle retire
une installation OpenSpec attestée par le verrou ou le socle géré. Quand le
projet gère OpenSpec séparément, la migration documentaire est une opération
explicite. Le plan annonce les chemins archivés et le commit de sauvegarde.
Les payloads archivés restent consultables avec leur empreinte d’origine.
Pour un changelog généré, prévisualiser puis appliquer
`blueprint changelog normalize --apply` pour enregistrer les redirections
vérifiées à partir de Git sans modifier les entrées historiques du registre.
L’application doit être idempotente et non destructive. Un projet choisit une
seule autorité par fonctionnalité et par type de donnée, même si les outils
coexistent durant la transition. Tester l’import répété, les liens, le retour
arrière, la CI Windows/Linux et la préservation des personnalisations enfant.
Faire auditer l’architecture, le comportement et les preuves avant la bascule.

Le premier inventaire `blueprint roadmap migration --json` sur DevBlueprint
a recensé 27 fichiers : 20 Markdown importables sur correspondance explicite
et 7 fichiers hors import (configuration, index et marqueurs). Un changement
peut couvrir plusieurs fonctionnalités ; aucun propriétaire n’est choisi par
défaut. L’import conserve le Markdown source et son empreinte dans un brouillon.
Il ne réinterprète ni les deltas, ni les liens relatifs, ni les critères de
clôture. Les imports de qualification ne doivent pas être confondus avec une
adoption définitive ou avec l’autorisation de supprimer les sources.

Risques principaux : pertes de liens et de preuves historiques, double écriture,
conflits de branches, divulgation de demandes et confusion entre validation et
publication. Restent à qualifier le format des événements et preuves, la portée
du registre d’alias et les règles de réconciliation concurrente. Le plan ne
modifie ni les cibles de publication ni le périmètre de M01.

## Nommage documentaire et maintenance de session

L’identifiant canonique reste dans les métadonnées et le nom du document
principal. Les dossiers de jalons et de fonctionnalités ajoutent une
description stable. Le résolveur accepte les chemins historiques et les noms
descriptifs, y compris dans les instantanés Git.

Le nommage fournit au moteur de liens une correspondance des chemins finaux.
Le moteur ajuste les références reconnues et laisse les sources historiques
verbatim intactes. Le réseau documentaire régénère les sections dont il
vérifie l’empreinte. Les liens générés utilisent le nom du fichier et un
fragment de chemin lorsqu’il faut distinguer des homonymes. Le changelog
conserve ses entrées canoniques et utilise ses redirections vérifiées pour
produire les vues courantes.

L’agent responsable ouvre une session locale au worktree lorsque des commits
sont demandés. Il associe un changelog à chaque commit fonctionnel puis
prépare la maintenance du lot. La préparation utilise une copie de l’état
commité. Seuls les fichiers dérivés validés sont reportés dans le worktree.
La qualification finale examine l’historique, les associations, les vues
générées et le contenu du commit terminal.

Un module déclare ses opérations de maintenance dans son manifeste
`maintenance`. Chaque opération indique son action, ses modes et son
caractère obligatoire. Les adaptateurs existants exécutent les opérations
activées dans la copie de qualification.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=cad097412442aff722a7223c0bacf8e64c4076e834be99249857313d8c87e0cd -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=569404450e9c24a6be45ec12c3b27800f63cddc87a332e8a708128b123aed6ae -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [roadmap](roadmap.md) |
| Associé à | [DES-109-moteur-universel-de-tests](DES-109-moteur-universel-de-tests.md) |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [deterministic-automation](../decisions/deterministic-automation.md) |
| Associé à | [M002](../roadmap/M002-ecosysteme-doutils-integre/M002.md) |
| Associé à | [M003](../roadmap/M003-environnement-ia-adaptatif/M003.md) |
| Associé à | [M004](../roadmap/M004-automatisation-intelligente-et-audits/M004.md) |
| Associé à | [M005](../roadmap/M005-industrialisation-et-maintenance/M005.md) |

<!-- blueprint:relations:end -->
