---
schema_version: 1
id: DEC-004
type: decision
title: Réseau documentaire Markdown de DevBlueprint V0.1
status: implemented
summary: Contrat distinct pour les fiches de tags, résolution locale par ID et artefacts dérivés.
tags: [documentation]
relations:
  - {type: relates_to, target: DEC-001}
---

# Réseau documentaire Markdown de DevBlueprint V0.1

Une fiche de tag est un nœud Markdown mais suit un schéma distinct. Son ID
`TAG-<nom>` dérive de son nom canonique. Les documents métier conservent
leurs ID, types, statuts et cibles de relation existants. La séparation
permet aux fiches d'avoir un résumé provisoirement vide et aux
commandes métier de garder leurs règles d'allocation et de validation.

Le YAML fait foi. La CLI résout les relations locales par ID, calcule les
relations inverses et génère les vues Markdown et JSON à la demande. Les
relations externes utilisent le couple projet et ID. Le projet peut
déclarer une URL HTTPS exacte pour une destination connue. Une destination
sans URL déclenche un avertissement ou une erreur selon la politique.

Les zones générées portent une empreinte du texte produit. Elle distingue
une vue périmée d'une modification directe de la vue. La synchronisation
prépare toutes les écritures avant application, conserve les octets
manuels et signale les conflits. Pour les nouveaux besoins, la V0.1
privilégie les tags plats. Les tags hiérarchiques et les migrations
automatiques de tags suivront un contrat de chemins et de traçabilité.

L'index réunit documents, fiches, appartenances et relations dans deux
collections. Il s'accompagne du rapport de validation existant. Cela
permet aux consommateurs de charger un seul graphe et aux agents de
parcourir le YAML courant lors d'une recherche locale.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=c15973f6cb4c873eb5f7e6401b8b0266be697d7a30cc52f3cea7bb031ae7588c -->

## Tags

- [documentation](../tags/documentation.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=f3ac38cb28f597ac2711571dcc306d0275bb446cda8e7e01d1567af5774a3c55 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [decisions](decisions.md) |

<!-- blueprint:relations:end -->
