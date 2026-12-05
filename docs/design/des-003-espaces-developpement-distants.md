---
schema_version: 1
id: DES-003
type: design
title: Espaces de développement distants
status: proposed
summary: Exécution des opérations de développement par MCP dans un conteneur Docker dédié.
tags: [automation, ai-agents]
relations:
  - {type: relates_to, target: ARC-001}
  - {type: relates_to, target: DES-001}
---

# Espaces de développement distants

Sur Windows ou Linux, l'utilisateur ouvre une session Codex ou Hermes avec son
compte habituel. Un serveur MCP donne accès au projet dans un conteneur Linux.
Le projet conserve ses fichiers et son historique si le conteneur est remplacé.

## Parcours à valider

1. Un projet enfant sans le module suit son parcours local.
2. L'utilisateur active le module, génère la recette et essaie Docker local.
3. Depuis Windows, Codex découvre les outils, modifie un fichier et lance un
   test dans le conteneur distant. La session suivante constate le diff Git.
4. L'opérateur remplace l'image. Les modifications non commitées persistent.
5. Les réglages et identifiants des clients existants sont préservés.

## Architecture

~~~mermaid
flowchart LR
    Client[Codex ou Hermes local] -->|stdio| SSH[OpenSSH]
    SSH -->|Commande imposée| Docker[Docker hôte]
    Client -->|stdio local| Docker
    Docker --> MCP[Serveur MCP non-root]
    MCP --> Volume[Volume de projet]
~~~

Le catalogue et le verrou contrôlent les actifs du module. La génération
réutilise le plan Docker de développement. Une roue DevBlueprint de la version
courante alimente le contexte de build dédié. Le SDK MCP fournit le transport.

Une clé SSH dédiée autorise une commande fixe sur l'hôte qui démarre une
session Compose sans terminal. Le client exige une clé d'hôte connue. Le
serveur et les outils s'exécutent sans réseau, sans socket Docker et sous un
utilisateur non-root. Le compte SSH et sa clé sont réservés au projet et
interdisent terminal et redirections. L'opérateur contrôle le lanceur et
alimente le volume vierge avec un bundle Git. Une seconde initialisation
refuse un volume déjà utilisé. Un nom fixe réserve le volume à une session
MCP à la fois. L'opérateur traite
les transferts Git externes hors session, car une liste de commandes ne peut
pas empêcher la publication dans un conteneur qui exécute des programmes
arbitraires avec accès réseau et identifiants.

Les opérations fichier refusent les liens et chemins hors périmètre. Les
commandes et validations consomment les droits du conteneur. Les instructions
du projet, le catalogue et les Skills sont consultables via MCP. Les outils
locaux de l'agent restent sous le contrôle de son runtime. Les données du projet
retournées par MCP peuvent parvenir au fournisseur IA.

## Alternatives évaluées

- MCP HTTP facilite le partage mais ajoute un service exposé et une gestion
  d'identité, de certificats et de sessions.
- Un contexte Docker distant sur le client donnerait accès au moteur entier.
- Un agent dans le conteneur détecterait les Skills nativement et déplacerait
  son authentification sur la machine distante.
- Un serveur MCP limité aux fichiers ne couvrirait pas les compilations et tests.

## Mise en œuvre et qualification

Le module distribué par Copier fournit sa recette, sa configuration et son
installateur. La CLI gère le cycle de vie local dans `remote_workspace.py`.
`remote_server.py` expose les fichiers, commandes et preuves du projet avec le
SDK MCP. Les tests couvrent la distribution, les limites et le protocole.
Docker, SSH et les versions clientes réelles exigent des essais distincts.
Sur TrueNAS, une VM Linux fournit le parcours standard. Une Custom App exige
une intégration du lanceur par l'administrateur de l'hôte.

## Références

- [Codex MCP](https://developers.openai.com/codex/mcp)
- [Hermes MCP](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)
- [Transport MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [SDK MCP Python](https://github.com/modelcontextprotocol/python-sdk)
- [Limites Docker](https://docs.docker.com/engine/containers/resource_constraints/)
- [Custom Apps TrueNAS](https://www.truenas.com/docs/scale/apps/installcustomappscreens/)

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=f7ef31ce48cdcba667811d78dfc47a4bd36ab247fd61941906188fd110f93ea0 -->

## Tags

- [automation](../tags/automation.md)
- [ai-agents](../tags/ai-agents.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=e6b7e3045c72e09d9dd3e153b951e0c6f5056c4f9f4e122fd643a4a3cfc4fedd -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [architecture](../architecture/architecture.md) |
| Associé à | [roadmap](roadmap.md) |

<!-- blueprint:relations:end -->
