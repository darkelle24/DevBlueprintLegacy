---
schema_version: 1
id: REV-010
type: review
title: Contre-audit Elephant Goldfish de DevBlueprint 1.0.0
status: draft
summary: Quatre P1 et preuves encore requises pour clôturer M01.
tags:
- release
relations:
- type: relates_to
  target: REV-009
- type: relates_to
  target: M001
- type: relates_to
  target: DEC-010
evidence:
- config/releases.yml
- config/roadmap.yml
- openspec/changes/release-management/tasks.md
created_on: '2026-12-01'
---

# Contre-audit Elephant Goldfish de DevBlueprint 1.0.0

Date 2026-12-01 · Verdict **bloqué pour la clôture de M01** · Aucun P0 confirmé.

Trois revues en contexte indépendant ont terminé un passage ciblé. Elles ont examiné les contrôles de release, la migration Copier et les critères de M01. Le candidat correspond aux fichiers de travail au-dessus de `c2114c0bafb5c84ade2198b055a4d4c6d97a4aaf`. L’empreinte des 82 chemins modifiés ou ajoutés est identique avant et après le contrôle. Ce rapport de travail porte sur cet état local. L’approbation de release exige un rapport admissible sur un commit exact.

Empreinte SHA-256 du relevé · `8acb01775b42500caa2735c9e45a435f4216b5b964f0eed8ec39ec13798aaad2`.

## Blocages P1

1. **La CI échoue avant les suites.** Le workflow installe la CLI 1.0.0, puis lance la préparation sur un verrou racine qui n’accepte que la CLI 0.1.x. Les commandes `setup --plan` et `validate --contracts-only` échouent sous Windows avec la CLI candidate. La dérogation vise uniquement la mise à jour Copier vers 1.0.0. La CLI installée 0.1.2 échoue elle aussi sur les nouveaux contrats et les fiches de roadmap dans cet état mixte. Références · `.github/workflows/ci.yml:30`, `blueprint.lock.yml:2`, `code/src/devblueprint/modules.py:210`.
2. **L’ordre adoption, audit et changement de version reste à prouver.** Le contrôle post-bump tolère un commit qui modifie uniquement les sources de version déclarées. Seul `pyproject.toml` est déclaré. L’adoption Copier change aussi le verrou et les métadonnées et périme un audit qui la précède. Le parcours doit être rejoué depuis un clone propre avec le contrôle d’audit après le changement de version. Références · `config/git.yml:10`, `code/src/devblueprint/release.py:42`, `code/src/devblueprint/audit.py:108`, `openspec/changes/release-management/tasks.md:21`.
3. **La reprise après interruption reste à documenter et à tester.** Le parcours nominal a réussi sous Windows. Une interruption peut laisser une mise à jour partielle que la tentative suivante refuse sur un arbre Git modifié. Il manque un essai d’interruption avec restauration depuis le commit de sauvegarde et nouvelle application. Le registre conserve `recovery_verified: false`, ce qui bloque déjà la release. Références · `config/releases.yml:646`, `docs/guides/bootstrap.md:79`, `code/src/devblueprint/distribution.py:401`.
4. **Le contrôle de preuve de migration ne la rattache pas au candidat.** Il vérifie les valeurs déclarées et la présence d’un fichier ordinaire dans Git. Le test accepte un fichier Markdown réduit à un titre. La preuve attendue doit identifier le candidat, les plateformes, les scénarios et les résultats exécutés. Références · `code/src/devblueprint/release.py:179`, `code/tests/integration/test_roadmap.py:519`.

## Critères de clôture encore ouverts

- `release plan --version 1.0.0` indique `ready: false`. M01-F05 est en cours et M01-F08 est planifiée et dépend de F05. Les tâches OpenSpec `release-management` et `roadmap-generations` restent ouvertes. Les références du guide et de M01 présentes dans les fichiers de travail ne sont pas encore disponibles au commit utilisé par le contrôle.
- La roue et l’archive source, les 51 tests d’intégration de préparation, le parcours Copier sur une copie et la validation complète sur une copie migrée constituent les preuves Windows déjà collectées. Linux natif, Docker réel, récupération après interruption et qualification des interfaces et runtimes déclarés restent à documenter sur le candidat. Les essais de REV-009 portent sur le cycle précédent.
- L’état Git examiné déclare encore 0.1.2 au dernier commit. `audit status --version 1.0.0` ne trouve aucun rapport admissible. Il reste à rattacher au candidat Git la qualification de la rupture, les preuves, la revue globale Elephant Goldfish, la revue d’architecture et l’approbation humaine.
- Le workspace distant M01-F07 est optionnel et hors du périmètre de la fiche 1.0.0. Son report et la qualification de base Codex/Hermes sont deux décisions distinctes.

## Recontrôle des cinq P1 du précédent audit

- P1-01 à P1-04 · Les correctifs et les régressions sont présents dans le code. Le plan exécuté confirme notamment que les freins de la roadmap et d’OpenSpec remontent. Cette revue n’a pas relancé toute la suite de régression.
- P1-05 · La migration d’un enfant, l’isolation Git et le contrôle de roadmap YAML ont été corrigés. Le parcours d’adoption du dépôt racine et sa CI restent bloquants pour 1.0.0. Le recontrôle historique 0.2.0 ne vaut pas attestation du nouveau candidat.

## Autres constats P2

- La commande publiée `--template .` vise le dépôt courant. Pour un enfant, le guide doit donner le chemin du checkout source DevBlueprint approuvé.
- Un P2 encore ouvert peut disparaître des décisions de release lorsque son rapport devient périmé.
- La borne `through` peut omettre des commits du cycle livré si elle est antérieure aux changements 1.0.0. Elle doit couvrir le périmètre de la version.
- Le design gagnerait à consigner les raisons de retenir l’approche choisie parmi les alternatives déjà relevées.

Avant et après la revue, `git diff --check` est passé. Les vérifications nouvelles portent sur le plan, l’état d’audit, les contrats et la compatibilité du verrou. Les équipes n’ont pas rejoué Linux, Docker ni les scénarios d’interruption dans ce passage.

<!-- blueprint:tags:start -->
<!-- blueprint:generated sha256=d867f9fa9077b36ddddd0e96a0feba0ade18b1c4fac3ce7000bb76f54bd603ad -->

## Tags

- [release](../tags/release.md)

<!-- blueprint:tags:end -->

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=c155a85c7d4ae53c6b627399b66a50e379c9865cfc53acdf2a18877b2ce1490e -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [REV-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0](REV-009-audit-de-cloture-v0-1-et-passage-vers-v0-2-0.md) |
| Associé à | [M001](../roadmap/M001-fondations-et-stabilisation/M001.md) |
| Associé à | [DEC-010-versionnement-produit](../decisions/DEC-010-versionnement-produit.md) |

<!-- blueprint:relations:end -->
