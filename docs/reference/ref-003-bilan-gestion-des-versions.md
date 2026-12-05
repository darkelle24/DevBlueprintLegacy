---
schema_version: 1
id: REF-003
type: reference
title: Bilan de la gestion des versions et des releases
status: implemented
summary: Périmètre livré, vérifications exécutées et conditions restantes pour clore la V0.1.
tags: [release, changelog, git]
relations:
  - {type: relates_to, target: GUIDE-010}
  - {type: relates_to, target: REF-002}
  - {type: relates_to, target: DES-001}
  - {type: relates_to, target: DEC-003}
---

# Bilan de la gestion des versions et des releases

## État du chantier

DevBlueprint reste déclaré en `0.1.2`, comme le socle installé et le
template candidat. La référence Git de départ est
`965452a78b44b230fe33312cf362dac9cda59279`. Aucun tag de publication local
n'était présent. Les sections `0.1.0` et `0.1.1` sont conservées comme
archives éditoriales. La migration a conservé les cinq entrées Git du
journal et leurs dates, descriptions et références.

Le jalon `v0-1` reste ouvert. Le registre désigne `0.1.2` comme cible locale
en développement sur la série `0.1.x`. Pour la clôture de ce jalon, la
version recommandée reste cette cible déjà déclarée. Elle relève de la
stabilisation. Le périmètre Copier et contrats publics exige un audit
ciblé et global, une validation des migrations et un accord humain.
Le chantier `v0-2` conserve ses objectifs et son statut proposé.

## Architecture et modifications

| Zone | Modifications |
| --- | --- |
| SemVer | `versions.py` partage la comparaison entre historique Git, module et mise à jour Copier. La source produit reste `pyproject.toml`. |
| CLI | `release_ledger.py` et `release_manager.py` s'appuient sur le standard Git, l'audit REV et la CLI existants. Ils ajoutent la migration, le rendu, les requêtes, l'inventaire, la simulation et le brouillon local. |
| Changelog | `config/releases.yml` contient une source structurée qui conserve les blocs historiques. `CHANGELOG.md` en dérive. Les identifiants Git suivent la chaîne de premier parent. |
| Catalogue | Le schéma module accepte les contraintes SemVer, la maturité, les contrats, l'historique et les migrations. Les versions du module et de l'outil verrouillé restent distinctes. |
| Copier et agents | Le template distribue la politique, les schémas, les instructions et les tâches VS Code. Les enfants conservent leur changelog, leur registre et leurs paramètres. Codex et Hermes utilisent les Skills déjà distribuées. |
| CI | Les workflows Git et release vérifient le journal et le verrou. La publication conserve son autorisation distincte. |
| Suivi | Le changement OpenSpec `release-management`, la roadmap, le suivi de clôture et le guide GUIDE-010 décrivent le périmètre et ses critères. |

`semantic-version` est verrouillé à `2.10.0`. `packaging.version` suit PEP
440, dont la comparaison et les identifiants diffèrent de SemVer.
Commitizen et semantic-release déterminent principalement le périmètre
depuis les commits. git-cliff produit des vues Git, tandis que DevBlueprint
vérifie aussi les rapports REV, les bornes de publication et OpenSpec.
Copier reste responsable du rendu et de la mise à jour du socle.

## Vérifications Windows

- Le verrou, OpenSpec, Markdownlint, Lychee, le réseau documentaire et la
  génération du journal passent avec `blueprint validate`.
- OpenSpec 2.2.0 valide strictement les quatre spécifications et le
  changement actif.
- Les contrôles vérifient les archives, la couverture des SHA, le rendu
  déterministe et la préservation du registre et du journal d'un enfant
  lors d'une mise à jour Copier.
- La construction du sdist et de la roue passe, ainsi que la vérification
  de leurs 102 fichiers distribués.
- La simulation de `0.1.2` rapporte les preuves absentes. Les essais
  de préparation et de finalisation avec blocages utilisent des dépôts
  Git jetables.
- Deux tests d'installation npm à profondeur élevée ont échoué sur Windows
  lors du nettoyage du cache temporaire. Les outils verrouillés ont
  ensuite fonctionné avec un répertoire d'installation temporaire plus court.

## Revue indépendante du diff

La revue indépendante a comparé les archives et les SHA avant et après
migration. Elle a aussi examiné les commandes, les audits, le verrou et
les protections Copier. Aucun P0 n'a été relevé sur ce périmètre.

Les corrections ont étendu la protection de l'historique aux commits qui
touchent aussi le produit, appliqué la même règle de compatibilité à la
suggestion et à la préparation, vérifié les entrées du candidat Git avant
le tag et pris en compte les P0/P1 des audits spécialisés. Elles alignent
aussi la simulation sur le brouillon, contrôlent la borne de la release
et exposent les archives dans les requêtes.

## Conditions restantes

Le module Elephant Goldfish est déclaré comme intégration planifiée dans
le catalogue du projet. La préparation s'appuie sur les rapports d'audit
locaux et garde la condition de clôture ouverte. Il reste à identifier
un candidat Git exact, établir la compatibilité, obtenir l'audit indépendant
de ce candidat et le contre-audit nécessaire, puis recueillir l'accord humain.
Les preuves historiques concernent leurs propres révisions.

Les contrôles Linux et Docker restent à exécuter dans la matrice CI.
L'utilisation interactive avec Codex et Hermes reste à vérifier sur le
socle actualisé. La mise à jour du socle auto-hébergé se fait par le parcours
Copier explicite. La migration de chaque enfant reste volontaire.
La publication distante relève d'une opération distincte de la CLI.

Le chantier a laissé la version produit, le tag, le push et la publication
dans leur état initial. Le journal des changements couvre les SHA existants.
Les futurs commits de cette implémentation seront associés à leurs SHA lors
du rattrapage avant intégration sur `main`.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=02cb5c8845f0643e5f8379fd502214d4c2355f07e5aa7cc7bbf8b6c66c75ceaf -->

## Tags

- [release](../tags/release.md)
- [changelog](../tags/changelog.md)
- [git](../tags/git.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=7364046fd40bf4d046f3225e16c8386a8dff25cd5d8b0380e092791be9539bd5 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [GUIDE-010-gestion-des-versions](../guides/GUIDE-010-gestion-des-versions.md) |
| Associé à | [REF-002-cloture-de-la-v0-1](REF-002-cloture-de-la-v0-1.md) |
| Associé à | [roadmap](../design/roadmap.md) |
| Associé à | [git-standard — decisions](../decisions/git-standard.md) |

<!-- blueprint:relations:end -->
