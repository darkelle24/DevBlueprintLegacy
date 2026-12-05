---
schema_version: 1
id: DES-109
type: design
title: Moteur universel de tests
status: proposed
summary: Architecture et qualification du futur module testing.
tags:
- automation
- ai-agents
- release
relations:
- type: relates_to
  target: DES-001
- type: relates_to
  target: ARC-001
- type: relates_to
  target: DEC-005
- type: relates_to
  target: DEC-010
- type: relates_to
  target: M002
- type: relates_to
  target: M003
- type: relates_to
  target: M004
- type: relates_to
  target: M005
- type: relates_to
  target: M006
- type: relates_to
  target: M007
- type: relates_to
  target: M008
created_on: '2026-12-04'
---

# Moteur universel de tests

## Point de départ observé

Le [paquet](../../pyproject.toml) utilise pytest et l’extra `test`. La
[CI](../../.github/workflows/ci.yml) installe cet extra et les outils verrouillés
par job Windows/Linux et version de Python. Elle lance pytest sans ordonnanceur
interne et sépare les cas Docker ; aucun mode xdist n’est configuré. Le poste de
développement peut déjà réutiliser un virtualenv et les installations partagées
du socle. Une réinstallation par scénario n’est donc pas une exigence générale.

Les [fixtures](../../code/tests/conftest.py) isolent registre local et paramètres
Git par test ; `generated` initialise un enfant Copier neuf à chaque demande.
Le coût répété est notamment le rendu de template, les dépôts temporaires et les
sous-processus Git. Un enfant de référence clonable peut servir aux tests qui
ne portent pas sur sa création. Ceux de bootstrap, d’installation propre et de
récupération doivent continuer à exercer les opérations réelles. Des cas Docker
construisent images et services en cycle contrôlé ; la préparation ne doit pas
être supprimée si elle fait partie de l’objet du test. Ports, bases, noms et
volumes Docker, verrous, dépôts et registres locaux sont des ressources à isoler
ou à réserver avant de paralléliser ; aucun inventaire exhaustif des conflits
ni profil de durée par phase n’est attesté ici.

La configuration racine cible Codex dans Docker et laisse Hermes désactivé ;
la présente validation utilise Hermes sur l’hôte Windows. Les deux parcours ne
prouvent pas les mêmes capacités. Docker Linux ne qualifie pas les primitives
Windows, et certains tests Git ont besoin de l’historique complet. Le futur pool
est indépendant de ces sessions ; un client ne déclare pas seul ses capacités.

## Architecture cible

`testing` est facultatif. Le SDK local est l’unique entrée métier pour CLI, CI,
agents, VS Code et futur Studio. Registry découvre et référence les tests ;
Selector produit la sélection et ses raisons ; Environment Manager prépare et
valide les dépendances ; Worker Pool réserve les workers et workspaces ;
Scheduler alloue ressources et verrous ; Runner supervise processus et
interruptions ; Reporting normalise, conserve et expose preuves et mesures.
Aucun modèle ni service distant n’est nécessaire au parcours minimal.

Le socle fournit contrat versionné, schémas, API, diagnostic, exemples minimaux
et suite de conformité. Chaque projet choisit le niveau suffisant : déclaratif
(commandes argumentées, formats, ressources), scripts locaux (sélecteurs,
conversion ou couverture spécifique), puis adaptateur local personnalisé.
Le contrat couvre détection, préparation, découverte, identifiants, test
individuel/sélection/suite, résultats et erreurs, couverture facultative,
parallélisme natif, granularité, nettoyage, compatibilité et invalidation.
Les limitations doivent être explicites. Le rapport distingue le périmètre
demandé du périmètre exécuté. Plusieurs intégrations peuvent cohabiter ;
l’intégration pytest de DevBlueprint reste dans son projet et ne figure pas
dans la distribution Copier. Les enfants gardent scripts, tests et configuration.

## Environnements, ordonnanceur et isolation

Séparer cinq identités : environnement, workspace, état du code, exécution et
preuve. Empreinte de l’environnement : OS/architecture, runtime et outils,
dépendances verrouillées, configuration, paramètres d’installation, image
Docker et contrat. Pas de SHA comme clé d’environnement par défaut ; prendre
en compte les chemins absolus, installations éditables et contraintes du
workspace. Des baux empêchent de modifier un environnement utilisé. Détecter
une instance invalide, la mettre en quarantaine puis réparer ou reconstruire.
Mutualiser objets immuables et téléchargements compatibles, pas l’état mutable
entre projets. Quotas, rétention et nettoyage protégés par les baux actifs.

Un worker peut démarrer plusieurs processus ; un conteneur peut héberger
plusieurs workspaces isolés. Réutiliser les conteneurs et dépendances sans
exposer le socket Docker. Capturer un état de code stable (incluant au besoin
les changements non committés et fichiers pertinents) par snapshot ou synchro
incrémentale, sans secrets ni caches étrangers. Isoler temp, Git, données,
ports, variables d’exécution, résultats et services ; libérer les ressources
après annulation. Fournisseurs et paramètres se séparent entre configuration
globale, projet et machine.

| Politique proposée | Usage |
| --- | --- |
| `persistent` | Réutilisation si l’état mutable est isolé ou réinitialisé de façon vérifiable. |
| `fresh_workspace` | Workspace neuf, conteneur et dépendances conservés ; Git, Copier et documentation. |
| `fresh_container` | Conteneur neuf sur image existante si possible ; bootstrap et installation propre. |
| `native` | Primitives propres à l’OS, notamment validations Windows sur Windows. |
| `fresh_system` | Étude M05 pour VM/snapshot contrôlé lorsque le système doit être vierge. |

Dès M02 : parallélisme borné, exclusivité sur ressources nommées, séquence sûre
si la capacité est inconnue et coordination avec la concurrence du framework.
M03 mutualise la file entre agents : priorités, origine, annulation et
préparation unique par empreinte. Fusionner seulement les demandes strictement
équivalentes en code, sélection, intégration, environnement et politique ; ne
pas transformer un ancien résultat en nouvelle preuve par défaut. M05 approfondit
min/max, ajout à la demande, expiration inactive, quotas (CPU, RAM, disque, GPU,
services), équilibrage par durée historique, workers distants et snapshots.

## Catalogue, portée et preuve

Le catalogue par projet sépare déclarations (criticité, catégorie, composant,
ressource, isolation et liens fonctionnels) des faits calculés (identité locale
à l’intégration, chemin, Git, renommages, versions publiées) et des exécutions
(statuts, durée, couverture, instabilité). Les identités provisoires servent
avant commit ; le rattachement définitif se calcule après commit sans écrire
son SHA dans ses propres fichiers. Merges et renommages conservent la provenance
si Git et l’intégration la prouvent ; l’ambiguïté reste visible. Aucun numéro de
version déduit d’une cible de roadmap ; les données générées ne polluent pas Git.

`changes` part des modifications locales ; `commit`, `branch` et `merge` se
fondent sur des bornes Git explicites et valident l’état intégré. `minor` se
fonde sur la publication antérieure pertinente ; sans borne fiable, élargir.
`major` couvre tous les tests applicables, y compris installation, distribution,
migration, récupération et plateformes. Le filtrage par fonctionnalité, module,
framework, catégorie, criticité, durée, ressource, environnement, dernier
résultat ou identifiant reste disponible. L’impact combine diff, relations
déclarées, imports, dépendances et couverture fraîche, puis Graphify facultatif.
Catalogue périmé, dépendance dynamique, configuration transverse ou incertitude
impliquent un élargissement jusqu’à la suite complète ; une sélection vide ne
valide pas un changement qui exige des tests.

La preuve lie état exact du candidat, empreintes de configuration et dépendances,
environnement pertinent, sélection et tests réellement exécutés. Elle garde les
échecs, ignorés, inapplicables motivés, interruptions et non-exécutés distincts.
Une preuve obsolète, non vérifiable ou incomplète ne valide rien. M04 réutilise
le registre d’événements, les audits et Release Management avec les modes
`disabled`, `manual`, `recommended`, `required` et les dérogations autorisées.
Roadmap, documentation et changelog portent des relations ou résumés,
pas une seconde source de résultats. L’activation de Graphify, RTK ou ccusage
ne conditionne pas le fonctionnement ; RTK et ccusage peuvent aider à mesurer
les sorties et le contexte quand la mesure est disponible.

## Parcours et qualification

Interface indicative : `blueprint test run --scope changes` orchestre la chaîne
complète ; `discover`, `list`, `status`, `validate`, `report`, `explain`,
`audit` et `benchmark` donnent des vues ciblées. Les actions `env`, `workers`
et `queue` sont des commandes de diagnostic et d’exploitation, pas des étapes
imposées à l’agent. Sortie compacte ou JSON bornée : totaux, premier diagnostic
actionnable, identifiant de rapport ; traces détaillées sur demande et logs
locaux protégés. `testing-setup` sélectionne et qualifie l’intégration locale,
`test-creation` écrit des tests indépendants et les relations non déductibles,
`test-audit` contrôle pertinence, fragilité, fuites et coût évitable. Ne pas
créer de Skill par langage ni dupliquer les calculs du SDK.

Comparer à code, suites, plateforme et dépendances identiques : préparation
froide/chaude, séquentiel/parallèle, complet/ciblé, snapshot complet/incrémental.
Mesurer séparément attente, installation, démarrage, préparation, découverte,
sélection, exécution, nettoyage et total ; compter installations, conteneurs,
reconstructions, taux de réemploi, ressources, tests, octets et tokens si
mesurables. Conserver les conditions d’essai, ne pas annoncer de gain avant
mesure. Comparer les échecs aux suites complètes périodiques et publier les
limites. Prouver sur DevBlueprint et un projet indépendant que les intégrations
locales se conforment et que plusieurs frameworks cohabitent sans modifier le
cœur. Qualifier Resolver et HexGameGodot après autorisations distinctes.

## Risques et décisions ouvertes

| Risque | Protection à qualifier |
| --- | --- |
| Régression manquée, catalogue ou couverture périmés | Repli explicable, exécutions complètes de référence, suivi des écarts. |
| Cache invalide, worker dégradé, état résiduel ou concurrence | Empreintes, baux, test de santé, workspaces isolés, reprise testée et verrous. |
| Surcharge et tests instables | Quotas, arbitrage entre processus et workers, suivi d’instabilité sans masquer les échecs. |
| Intégrations incompatibles ou hostiles, secrets dans les logs | Conformité, provenance, accès minimaux, réseau borné, isolation jetable et occultation. |
| Preuve falsifiée ou plateforme incorrecte | Vérifier identité, intégrité, origine et environnement ; aucune équivalence Linux/Windows implicite. |
| Écrasement Copier ou complexité excessive | Conserver les fichiers du projet, en vérifier la migration, préférer le déclaratif et livrer progressivement. |

Restent à décider sur prototype : formats et versionnement du protocole,
stockage durable et limites de rétention, mécanisme de snapshot, deuxième
framework de qualification, politique de démarrage du pool, critères de
confiance et éventuelles signatures des preuves. Les identifiants, dépendances
et clôtures sont dans le [manifeste](../../config/roadmap.yml) ; les exigences
vérifiables et tâches restent dans la
[proposition OpenSpec](../roadmap/archive/PROJECT-legacy-proposal-11bf5c03966f15c0.md).

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=cad097412442aff722a7223c0bacf8e64c4076e834be99249857313d8c87e0cd -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)
- [release](../tags/release.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=9cd79d27157a24fc6843e981fa23fefbd7d666f31cc3f27c0c66c3ffd1b87dcc -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [roadmap](roadmap.md) |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [deterministic-automation](../decisions/deterministic-automation.md) |
| Associé à | [DEC-010-versionnement-produit](../decisions/DEC-010-versionnement-produit.md) |
| Associé à | [M002](../roadmap/M002-ecosysteme-doutils-integre/M002.md) |
| Associé à | [M003](../roadmap/M003-environnement-ia-adaptatif/M003.md) |
| Associé à | [M004](../roadmap/M004-automatisation-intelligente-et-audits/M004.md) |
| Associé à | [M005](../roadmap/M005-industrialisation-et-maintenance/M005.md) |
| Associé à | [M006](../roadmap/M006-adoption-et-maturite-operationnelle/M006.md) |
| Associé à | [M007](../roadmap/M007-devblueprint-studio/M007.md) |
| Associé à | [M008](../roadmap/M008-ecosysteme-ouvert/M008.md) |

<!-- blueprint:relations:end -->
