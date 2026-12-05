---
schema_version: 1
id: GUIDE-011
type: guide
title: Utiliser un espace de développement Docker
status: draft
summary: Déploiement, connexion, diagnostic et récupération d'un espace Docker pour Codex et Hermes.
tags: [automation, ai-agents]
relations:
  - {type: relates_to, target: DES-003}
---

# Utiliser un espace de développement Docker

Le module lance un serveur MCP dans un conteneur Linux dédié au projet. Codex
et Hermes continuent d'utiliser le compte configuré sur votre ordinateur.
Pour travailler directement dans votre projet local, sélectionnez le mode
`local` et utilisez votre agent comme d'habitude.

## Démarrage avec Docker local

À la racine du projet enfant, utilisez la roue qui a installé votre CLI
DevBlueprint. Pour en produire une depuis le dépôt source, exécutez
`python -m build --wheel` avec les dépendances de développement installées.

~~~powershell
blueprint remote init --mode docker-local --agent codex
blueprint module install remote-workspace
blueprint remote generate --wheel C:/chemin/devblueprint-1.0.0-py3-none-any.whl
# Utiliser le nom renvoyé par remote generate.
docker compose --project-name <nom-compose> -f .local/remote-workspace/deployment/compose.yaml build workspace
~~~

L'opération de génération utilise `blueprint docker plan --target development`
et place la recette, le plan et la roue dans un contexte de build dédié sous
`.local/remote-workspace/deployment`. Le plan recense les recettes et outils
actifs. Pour les dépendances spécifiques au projet, utilisez une image de
développement déjà préparée, référencée par digest dans la configuration.
La recette attend une base Debian compatible `apt-get`, avec Python et
`venv`. Préinstallez les runtimes, bibliothèques et outils nécessaires
aux commandes hors ligne du projet. L'image fournie installe DevBlueprint,
le SDK MCP verrouillé, Git, patch et ripgrep.

Alimentez une fois le volume avec un bundle provenant d'un dépôt de confiance.
L'exemple exporte une branche nommée `main`. Remplacez-la par votre branche.
Le bundle contient l'historique commité de cette branche. Conservez vos
modifications non commitées dans leur copie de travail initiale. Si
l'import est interrompu avant que le dépôt soit en place, relancez-le.
L'opérateur peut retirer un dossier de préparation orphelin après l'arrêt
du conteneur de session et une vérification du volume.

~~~powershell
git bundle create C:/chemin/projet.bundle main
blueprint remote seed --bundle C:/chemin/projet.bundle --branch main
blueprint remote doctor
blueprint remote connect --agent codex
~~~

Le résultat de `connect` indique le fragment Codex généré. Pour ajouter
directement l'entrée à une configuration existante, indiquez son chemin
absolu, par exemple sous Windows :

~~~powershell
blueprint remote connect --agent codex --config-file "$env:USERPROFILE/.codex/config.toml" --plan
blueprint remote connect --agent codex --config-file "$env:USERPROFILE/.codex/config.toml"
~~~

En mode `docker-local` sous Windows, la configuration Codex transmet la variable
`ProgramFiles` au lanceur Docker pour qu'il trouve Compose. Relancez
`blueprint remote connect` pour actualiser une connexion existante.

Rechargez Codex ou ouvrez une nouvelle session. Appelez `workspace_context`
avec `agent: codex`, lisez `AGENTS.md` avec `read_file`, puis demandez à
l'agent d'éditer un fichier et d'exécuter un test. La configuration de
projet locale de Codex peut exiger la confiance du projet. Utilisez la
configuration utilisateur si vous lancez Codex depuis un dossier vide dédié.

## Serveur Linux avec SSH

1. Transférez seulement `.local/remote-workspace/deployment` vers un répertoire
   de déploiement dédié sous le contrôle de l'opérateur. Le compte SSH doit
   utiliser un Docker rootless dédié ou un mécanisme d'exécution fixe mis
   en place par l'administrateur. Le répertoire et ses parents doivent être
   inaccessibles en écriture au compte d'accès SSH et à l'espace MCP.
2. Exécutez `docker compose --project-name <nom-compose> -f compose.yaml build workspace` dans le
   répertoire de déploiement. Utilisez le même moteur pour les commandes
   d'administration et le lanceur. Installez le lanceur avec des fins de
   ligne LF et le mode exécutable.
3. Lisez le champ `name` de `compose.yaml`. Alimentez le volume une seule
   fois en lançant, sur le serveur, la commande suivante. Remplacez
   `<nom-compose>` et `main` par les valeurs de votre projet.

   ~~~sh
   docker compose --project-name <nom-compose> -f compose.yaml run -T --rm --no-deps --pull never      --name <nom-compose>-session workspace --seed main < /chemin/projet.bundle
   ~~~

4. Créez une clé SSH dédiée sur le poste. Dans la liste de clés autorisées
   contrôlée par l'administrateur, associez sa clé publique à
   `restrict,command="/chemin/absolu/ssh-launcher.sh"`. Réservez le compte
   à ce projet. Exigez l'authentification par clé, interdisez les
   redirections et les terminaux et interdisez les autres accès au compte.
   Le lanceur exige la commande `blueprint-workspace` et lance un processus
   Docker fixe sans terminal. Le shell et ses fichiers d'initialisation
   doivent garder la sortie standard libre pour MCP.
5. Épinglez la clé publique de l'hôte dans un fichier `known_hosts` dédié
   après avoir vérifié son empreinte auprès de l'opérateur. Utilisez
   `[adresse]:port` comme entrée pour un port autre que 22. Une clé privée
   chiffrée peut être chargée dans votre agent SSH local. Le client démarre
   en mode non interactif et le transfert de l'agent est interdit.

Depuis Windows ou Linux, configurez le profil et ajoutez le client choisi :

~~~text
blueprint remote init --mode docker-remote --host dev.example.net --port 2225 --user workspace --identity-file <chemin-absolu-cle> --known-hosts-file <chemin-absolu-known-hosts> --agent codex
blueprint remote test
blueprint remote connect --agent codex
~~~

Les chemins suivis par Git restent dans le projet distant. Le projet local
utilisé pour configurer l'agent peut être un projet DevBlueprint minimal.

## Hermes

Sélectionnez `--agent hermes` à l'initialisation ou lors de la connexion.
Passez le chemin absolu du `config.yaml` du profil Hermes utilisé pour
l'ajout automatique. Un fragment YAML est généré si vous omettez ce chemin.

~~~sh
blueprint remote connect --agent hermes --config-file "$HOME/.hermes/config.yaml"
~~~

Dans une nouvelle session, utilisez `workspace_context` avec
`agent: hermes`. Les opérations distantes restent disponibles même lorsque
les Skills du projet doivent être ouvertes avec `read_file`. Si le projet
utilise Hermes pour ses workflows, activez-le dans son `project.yml`.

## TrueNAS SCALE

Le parcours SSH standard peut tourner dans une VM Linux avec Docker.
Pour une installation native, TrueNAS SCALE avec prise en charge des Custom
Apps Docker propose **Apps → Discover Apps → Install via YAML**. Construisez
et publiez l'image sur un registre approuvé. Dans le YAML déployé, remplacez
`build` par l'image publiée, conservez l'utilisateur `20001:20001`, les
limites et les réglages de sécurité. Configurez l'application pour
provisionner un volume propre au projet. Le serveur MCP attend une entrée
standard ouverte par son client. Une Custom App qui lance directement le
serveur MCP en arrière-plan ne fournit pas cette entrée.
L'utilisation d'un dataset pour les sauvegardes exige des droits de lecture
et d'écriture pour l'UID/GID 20001. Gardez les ports de gestion et l'accès
SSH sous le contrôle de l'administrateur. La recette MCP ne publie aucun port.

Le lanceur généré vise Docker Compose sur un hôte Linux. Le raccordement
d'une Custom App et de son volume à un lanceur administré sur TrueNAS doit
être validé sur la version du serveur avant usage. Le parcours VM emploie
le lanceur fourni. Sauvegardez le volume ou le dataset puis vérifiez une
recréation avec un fichier non commité avant de déplacer un projet actif.
[Installer une Custom App TrueNAS](https://www.truenas.com/docs/scale/apps/installcustomappscreens/)

## Configuration et isolation

Les paramètres communs du module vont dans `config/modules/remote-workspace.yml`.
Les paramètres privés et la sélection de connexion vont dans
`.local/config/modules/remote-workspace.yml`. Les deux fichiers suivent le
format `schema_version: 1` et `values:`. Le module accepte `mode`,
`base_image` avec digest, `cpu`, `memory_mb` et `agents`. Placez
`host`, `port`, `user`, `identity_file` et `known_hosts_file` dans
la configuration locale. Gardez la valeur locale de `workspace_name` en cas de
déplacement du dossier de préparation. Les options d'initialisation
permettent de régler l'image de base, le CPU et la mémoire. Les clés
restent dans vos dossiers SSH locaux.

La recette utilise un utilisateur non-root, un système d'image en lecture
seule, un volume de projet, une zone temporaire, des limites CPU, RAM et
processus, et un réseau désactivé. L'opérateur garde le moteur Docker, les
clés Git et les comptes du registre hors de l'espace MCP. N'ajoutez ni
socket Docker, ni montage hôte sensible, ni données d'authentification dans
l'image ou le volume. Les accès Git réseau sont des opérations de
l'opérateur. Vous pouvez transférer un nouveau bundle ou publier depuis une
copie de maintenance approuvée. Préservez les modifications du volume et
arrêtez la session avant une opération d'administration.

Docker limite le processus MCP. Les outils locaux et les confirmations sont
sous le contrôle de Codex ou Hermes. Traitez le contenu du projet et les
sorties de tests comme des données pouvant être retournées au client puis
envoyées au fournisseur IA. Les commandes exécutent les programmes autorisés
par les droits du conteneur. Un délai d'exécution arrête le groupe de processus
de la commande. Un programme qui se détache peut rester actif jusqu'à la
fermeture du conteneur de session. Les tests qui dépendent d'un service externe
s'exécutent dans une cible dédiée.

## Diagnostic, mise à jour et retrait

- `blueprint remote status` affiche le mode et la présence de la génération.
- `blueprint remote doctor` distingue un problème de connexion, de démarrage
  ou de protocole et vérifie les droits sur un fichier temporaire ainsi que
  l'utilisateur, le réseau et les capacités du conteneur.
- Si Docker rapporte une session déjà existante, fermez d'abord le client.
  Sur un moteur administré, vérifiez puis arrêtez le conteneur
  `<nom-compose>-session` si la session est orpheline. Une session par
  volume est disponible à la fois.
- `blueprint remote update --wheel <roue>` régénère les actifs gérés. Fermez
  la session, sauvegardez le volume et reconstruisez ou redéployez l'image.
  Conservez le même nom Compose et le même volume. Gardez les archives et
  caches de build dans les ressources de l'opérateur.
- `blueprint remote disconnect --agent codex --config-file <chemin>` retire
  l'entrée gérée. Sans chemin, la commande désactive le fragment local.
  `blueprint module uninstall remote-workspace` retire l'installation locale
  et `blueprint module disable remote-workspace` retire son activation.
  La sauvegarde ou suppression du volume reste une opération distincte.

## Essai de qualification sur un vrai serveur

Exécutez le diagnostic et vérifiez la découverte des outils dans les versions
de Codex et Hermes utilisées. Créez un fichier via MCP, exécutez un test
sur son contenu, puis consultez `git_status`. Fermez la connexion et
vérifiez que le fichier est présent au redémarrage du client et après une
reconstruction du conteneur. Vérifiez aussi qu'une clé hôte incorrecte
bloque la connexion, que la clé dédiée ne donne ni terminal ni redirection
et qu'une seconde session simultanée échoue. Relevez les versions de Windows,
Linux, Docker et des clients ainsi que la version TrueNAS lorsque pertinente.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=f7ef31ce48cdcba667811d78dfc47a4bd36ab247fd61941906188fd110f93ea0 -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=460ea68b3840f89b4f699e4f7758802d6064c0c1e54ed15dd46d7ea64f00d712 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [DES-003-espaces-developpement-distants](../design/DES-003-espaces-developpement-distants.md) |

<!-- blueprint:relations:end -->
