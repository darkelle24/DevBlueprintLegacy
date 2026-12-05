# Journal des changements

<!-- markdownlint-disable MD024 -->

<!-- markdownlint-disable-next-line MD036 -->
**Version actuelle : [V1.0.0](#version-100)** · [← Version précédente : V0.1.2](changelog/CHANGELOG-V0.md#version-012)

---

<!-- blueprint:commit 24bcd6cae4d8946e8bdb61665be9d97396b66399 -->
## 🐛 fix(changelog,windows): read long Git paths by blob ID

Date : 2026-12-05 · Version : [V1.0.0](#version-100)
Commit : [`24bcd6cae4d8`](https://github.com/darkelle24/DevBlueprint/commit/24bcd6cae4d8946e8bdb61665be9d97396b66399)

### Résumé

Keep the changelog usable after committing long roadmap paths on Windows.

### 🐛 Corrections

- 🐛 fix(changelog, windows): Read historical files from their resolved Git blob IDs rather than passing long revision-and-path arguments to Git for Windows.

### Références et traçabilité

**📚 Documentation :**

- [git-standard](<docs/guides/git-standard.md>)

<!-- blueprint:commit 5d7b177053b0002decca1bc8ec5a132941e681ec -->
## ✨ feat(docs,git): normalize document names and automate commit maintenance

Date : 2026-12-05 · Version : [V1.0.0](#version-100)
Commit : [`5d7b177053b0`](https://github.com/darkelle24/DevBlueprint/commit/5d7b177053b0002decca1bc8ec5a132941e681ec)

### Résumé

Normalize document names and make commit-session maintenance reproducible.

### ✨ Fonctionnalités

- ✨ feat(docs, roadmap): Add descriptive roadmap folders and normalize document names while preserving stable identifiers and repairing references.
- ✨ feat(git, changelog): Add branch-scoped commit sessions, immediate changelog records, deferred maintenance, and pre-push checks for commit messages and project state.

### 🐛 Corrections

- 🐛 fix(docs, changelog): Verify historical redirects against the rename commit, preserve empty local files, and handle Windows line endings during changelog generation.

### Références et traçabilité

**🧪 Tests et rapports de tests :**

- [M005-F007-T001-qualification-du-nommage-et-des-sessions-git](<docs/roadmap/M005-industrialisation-et-maintenance/F007-diagnostic-et-reparation/tests/M005-F007-T001-qualification-du-nommage-et-des-sessions-git.md>)

**📚 Documentation :**

- [documentation](<docs/guides/documentation.md>)
- [git-standard](<docs/guides/git-standard.md>)

<!-- blueprint:commit 42a5b31429370fd2b0119ff6cd30e1b9e2dd521d -->
## ✨ feat(changelog,docs): archive major versions and repair project references

Date : 2026-12-05 · Version : [V1.0.0](#version-100)
Commit : [`42a5b3142937`](https://github.com/darkelle24/DevBlueprint/commit/42a5b31429370fd2b0119ff6cd30e1b9e2dd521d)

### Résumé

Archive earlier major changelog generations and maintain project references through deterministic link repair.

### ✨ Fonctionnalités

- ✨ feat(changelog): Generate major-version archives and an index while preserving history, relative links and version navigation.
- ✨ feat(docs): Add reference checks and repairs for changed files, commits, explicit moves and the full project, with conservative historical resolution.
- ✨ feat(git, vscode): Validate staged references without rewriting the index and expose repair tasks, agent guidance and CI checks in generated projects.

### ✅ Tests

- ✅ test(changelog, docs): Cover archive navigation, reference repair and staged destination checks; document Windows verification results and remaining limits.

### 📝 Documentation

- 📝 docs(changelog, roadmap): Migrate the existing V0 history into its archive and document architecture, commands and the originating request.

### Références et traçabilité

**🧪 Tests et rapports de tests :**

- [M004-F010-T003-verifications-de-larchivage-majeur-et-de-la-reparation-des-l](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/tests/M004-F010-T003-verifications-de-larchivage-majeur-et-de-la-reparation-des-l.md>)

**📚 Documentation :**

- [documentation](<docs/guides/documentation.md>)
- [git-standard](<docs/guides/git-standard.md>)

<!-- blueprint:commit 0e1537f4ac40d87ecb32f6e474e2d718035c1983 -->
## 💥 feat(roadmap,modules)!: adopter le cycle natif sans OpenSpec

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`0e1537f4ac40`](https://github.com/darkelle24/DevBlueprint/commit/0e1537f4ac40d87ecb32f6e474e2d718035c1983)

### Résumé

Adopte une roadmap documentaire canonique et retire OpenSpec après archivage vérifié des sources et de leurs références.

### 💥 Ruptures de compatibilité

- 💥 feat(roadmap, modules)!: Retirer le module, ses commandes et ses contrôles OpenSpec du socle et du template distribués.

### ✨ Fonctionnalités

- ✨ feat(roadmap): Porter les définitions de jalon, fonctionnalité et sous-tâche dans la documentation, enregistrer les demandes originales et retrouver leurs preuves par périmètre.

### 🐛 Corrections

- 🐛 fix(roadmap, distribution): Vérifier et restaurer les écritures de migration, préserver les fichiers gérés par les projets enfants et conserver les octets et les liens des archives.
- 🐛 fix(release, changelog): Résoudre les identifiants historiques, préserver les références publiées et exiger les preuves et l’acceptation pour la livraison native.
- 🐛 fix(documentation): Contrôler les documents Markdown tout en préservant les demandes originales et les imports dont l’empreinte est attestée.

### ✅ Tests

- ✅ test(roadmap, distribution, release): Rejouer les migrations depuis la CLI 0.1.2 et couvrir le retour arrière, les liens, l’intégrité des imports Git et la qualification des releases.

### 📝 Documentation

- 📝 docs(roadmap, modules): Actualiser la roadmap du projet, les guides, les workflows et la procédure de retrait d’OpenSpec.

### Compatibilité et migration

💥 **BREAKING CHANGE**

> Les commandes DevBlueprint dédiées au module OpenSpec sont retirées. Les consultations et les vérifications de publication continuent à résoudre les anciens identifiants de roadmap.
> Prévisualiser la migration de structure et le retrait des sources. Le plan Copier annonce les archives à créer et le commit de sauvegarde. Les projets qui gèrent OpenSpec séparément utilisent la migration explicite.

### Références et traçabilité

**🚀 Fonctionnalités :**

- [M005-F011](<docs/roadmap/M005-industrialisation-et-maintenance/F011-migration-verifiable-depuis-openspec/M005-F011.md>)
- [M005-F012](<docs/roadmap/M005-industrialisation-et-maintenance/F012-retrait-complet-dopenspec-apres-qualification/M005-F012.md>)

**🏗️ Conception et architecture :**

- [DES-110-cycle-de-d-veloppement-natif](<docs/design/DES-110-cycle-de-d-veloppement-natif.md>)

**📚 Documentation :**

- [bootstrap](<docs/guides/bootstrap.md>)

<!-- blueprint:commit fb1f5a1ce3e4829e65a68cc5723df459df903be6 -->
## ✨ feat(changelog): tracer les validations publiées et normaliser la navigation

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`fb1f5a1ce3e4`](https://github.com/darkelle24/DevBlueprint/commit/fb1f5a1ce3e4829e65a68cc5723df459df903be6)

### Résumé

Normalise la navigation du journal et rattache aux publications les jalons et fonctionnalités dont la validation est attestée par Git.

### ✨ Fonctionnalités

- ✨ feat(changelog): Générer le sommaire et les liens de version à partir des ancres Markdown natives, en conservant les anciens alias.
- ✨ feat(changelog): Figer les validations et revalidations au tag dans le registre existant et exposer leur traçabilité dans l’index JSON.
- ✨ feat(changelog): Normaliser le journal historique de façon idempotente et ne rediriger les liens supprimés qu’après vérification de leur provenance.

### ✅ Tests

- ✅ test(changelog): Couvrir les collisions d’ancres, les importations natives et les preuves de validation dans des projets jetables.

### 📝 Documentation

- 📝 docs(changelog): Mettre à jour les guides, les instructions et les compétences distribués, et consigner les vérifications et leurs limites.

### Références et traçabilité

**💬 Prompts et demandes :**

- [M004-F010-P003-navigation-markdown-et-validations-publiees](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/prompts/M004-F010-P003-navigation-markdown-et-validations-publiees.md>)

**🔍 Audits et revues :**

- [M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/audits/M004-F010-A002-audit-de-la-navigation-et-de-la-tracabilite-publiee.md>)

**🧪 Tests et rapports de tests :**

- [M004-F010-T002-verifications-de-la-navigation-et-de-la-tracabilite-publiee](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/tests/M004-F010-T002-verifications-de-la-navigation-et-de-la-tracabilite-publiee.md>)

<!-- blueprint:commit b449df5aa03d275a5498b31679d673b74e61e58a -->
## ✨ feat(changelog): classer et migrer les références documentaires

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`b449df5aa03d`](https://github.com/darkelle24/DevBlueprint/commit/b449df5aa03d275a5498b31679d673b74e61e58a)

### Résumé

Classe les liens documentaires du changelog et fournit une migration reproductible du journal historique.

### ✨ Fonctionnalités

- ✨ feat(changelog): Résoudre les noms, catégories et identifiants documentaires, distinguer les fichiers homonymes et exposer les références structurées par SHA.
- ✨ feat(changelog): Prévisualiser et appliquer une normalisation idempotente qui préserve les destinations, les intitulés personnalisés et les preuves de provenance.

### 📝 Documentation

- 📝 docs(changelog): Documenter la commande et consigner le prompt, les résultats des tests et l’auto-relecture de la migration des 46 références historiques.

### ✅ Tests

- ✅ test(changelog): Vérifier la saisie, le merge et la publication, ainsi que l’installation du schéma dans un projet Copier jetable.

### Références et traçabilité

**🚀 Fonctionnalités :**

- [M004-F010](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/M004-F010.md>)

**🔍 Audits et revues :**

- [M004-F010-A001-auto-relecture-des-references-du-changelog](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/audits/M004-F010-A001-auto-relecture-des-references-du-changelog.md>)

**🧪 Tests et rapports de tests :**

- [M004-F010-T001-verifications-des-references-du-changelog](<docs/roadmap/M004-automatisation-intelligente-et-audits/F010-references-documentaires-du-changelog/tests/M004-F010-T001-verifications-des-references-du-changelog.md>)

**📚 Documentation :**

- [git-standard](<docs/guides/git-standard.md#classer-et-migrer-les-références>)

<!-- blueprint:commit c0dedc9dabd9761aa1015b8bcbcfa29195ce2b57 -->
## ✨ feat(roadmap): structurer les documents du cycle natif

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`c0dedc9dabd9`](https://github.com/darkelle24/DevBlueprint/commit/c0dedc9dabd9761aa1015b8bcbcfa29195ce2b57)

### Résumé

Structure les documents du cycle natif dans la roadmap et prépare le retrait progressif d’OpenSpec.

### ✨ Fonctionnalités

- ✨ feat(roadmap): Créer, résoudre, mettre à jour et exporter les documents du cycle avec des identifiants, des modèles et des schémas versionnés.
- ✨ feat(roadmap): Inventorier les sources OpenSpec historiques et prévisualiser leur import explicite en conservant les originaux.
- ✨ feat(roadmap): Valider les catégories, les composants et les dépendances des documents natifs dans le réseau documentaire.

### 📝 Documentation

- 📝 docs(roadmap): Mettre à jour le design, les jalons et les consignes distribuées pour le parcours natif.

### ✅ Tests

- ✅ test(roadmap): Couvrir les opérations documentaires, les contrats et la préservation des sources lors de l’import.

### Références et traçabilité

**🎯 Jalons :**

- [M002](<docs/roadmap/M002-ecosysteme-doutils-integre/M002.md>)
- [M005](<docs/roadmap/M005-industrialisation-et-maintenance/M005.md>)

**🧪 Tests et rapports de tests :**

- [test\_lifecycle](<code/tests/integration/test_lifecycle.py>)

**🏗️ Conception et architecture :**

- [DES-110-cycle-de-d-veloppement-natif](<docs/design/DES-110-cycle-de-d-veloppement-natif.md>)

<!-- blueprint:commit ed410df9ff42908fb973d921c9b0035b6ad8d901 -->
## ✨ feat(roadmap): introduire le contexte natif de développement

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`ed410df9ff42`](https://github.com/darkelle24/DevBlueprint/commit/ed410df9ff42908fb973d921c9b0035b6ad8d901)

### Résumé

La roadmap prépare le cycle de développement natif et la CLI fournit un premier contexte ciblé sans lancer OpenSpec.

### ✨ Fonctionnalités

- ✨ feat(roadmap): Lire les documents utiles au démarrage ou à la reprise et signaler les fichiers absents et les textes tronqués.

### 📝 Documentation

- 📝 docs(roadmap): Planifier des dossiers natifs, la reprise et une transition non destructive qui préserve les contrôles OpenSpec jusqu’à qualification.

### ✅ Tests

- ✅ test(roadmap): Vérifier la résolution des identifiants, les limites UTF-8 et la conservation des prompts des projets enfants lors d’une mise à jour Copier.

### Références et traçabilité

**🏗️ Conception et architecture :**

- [DES-110-cycle-de-d-veloppement-natif](<docs/design/DES-110-cycle-de-d-veloppement-natif.md>)

<!-- blueprint:commit bfb30d565b6490984d5fe0fd41015cbfb9b7123b -->
## 📝 docs(roadmap): planifier le moteur universel de tests

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`bfb30d565b64`](https://github.com/darkelle24/DevBlueprint/commit/bfb30d565b6490984d5fe0fd41015cbfb9b7123b)

### Résumé

La roadmap planifie un moteur universel de tests sans modifier le périmètre M01 ni implémenter le module.

### 📝 Documentation

- 📝 docs(roadmap): Planifier de M02 à M08 les intégrations locales, la sélection, la réutilisation des environnements, la parallélisation et la qualification.
- 📝 docs(roadmap): Décrire les risques, les preuves attendues et les critères de conformité dans DES-109 et OpenSpec.

### Références et traçabilité

**🏗️ Conception et architecture :**

- [DES-109-moteur-universel-de-tests](<docs/design/DES-109-moteur-universel-de-tests.md>)

**📋 Spécifications :**

- [PROJECT-legacy-proposal-11bf5c03966f15c0](<docs/roadmap/archive/PROJECT-legacy-proposal-11bf5c03966f15c0.md>)

<!-- blueprint:commit 3385d3fc2e0b5a44429a6cf09932288da8ddf1da -->
## ✨ feat(changelog): automatiser la saisie et la navigation entre versions

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`3385d3fc2e0b`](https://github.com/darkelle24/DevBlueprint/commit/3385d3fc2e0b5a44429a6cf09932288da8ddf1da)

### Résumé

Le journal continu se renseigne depuis un JSON sémantique et relie les versions réellement déclarées dans Git.

### ✨ Fonctionnalités

- ✨ feat(changelog): Enregistrer un commit en un appel avec ses métadonnées dérivées et une confirmation compacte.
- ✨ feat(changelog): Relier les entrées et périodes aux versions historiques, indépendamment de la publication.

### 🐛 Corrections

- 🐛 fix(changelog): Refuser une consolidation qui altère le registre cible ou dont le contenu ne correspond pas aux parents documentés.
- 🐛 fix(changelog): Adopter le schéma Copier préinstallé uniquement lorsque le contenu géré est identique.

### ✅ Tests

- ✅ test(changelog): Couvrir la reprise, les merges, les ancres et les mises à jour des projets enfants.

### Références et traçabilité

**📋 Spécifications :**

- [M001-F006-legacy-spec-9e938066ff53e653](<docs/roadmap/M001-fondations-et-stabilisation/F006-roadmap-et-versionnement-par-generations/archive/M001-F006-legacy-spec-9e938066ff53e653.md>)

**📚 Documentation :**

- [git-standard](<docs/guides/git-standard.md#rattrapage-revue-et-traçabilité>)

<!-- blueprint:commit a67d2bbad010f1eb753711bd0b392758e4f1d4cf -->
## ✨ feat(changelog): introduire le journal continu par branche

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`a67d2bbad010`](https://github.com/darkelle24/DevBlueprint/commit/a67d2bbad010f1eb753711bd0b392758e4f1d4cf)

### Résumé

Le journal devient un historique continu par branche, indépendant de la qualification et de la publication des releases.

### ✨ Fonctionnalités

- ✨ feat(changelog): Afficher la version déclarée et conserver les entrées par SHA dans l’ordre du premier parent.
- ✨ feat(git, changelog): Prévisualiser et consolider les vrais merges en rattachant chaque ligne à ses commits d’origine.

### ✅ Tests

- ✅ test(integration): Vérifier la consolidation imbriquée et la préservation des personnalisations Copier.

### Compatibilité et migration

> Le format continu est adopté explicitement dans les projets enfants.
> Le contre-audit du commit a signalé des blocages de sûreté ; ne pas assimiler ce commit à un candidat qualifié.

### Références et traçabilité

**📚 Documentation :**

- [git-standard](<docs/guides/git-standard.md#intégrer-une-branche-documentée>)

<!-- blueprint:commit c970275ddefd84d2379b1b7656e4dc982bca85e5 -->
## 🐛 fix(release, changelog): Réconcilier le cycle des versions

Date : 2026-12-04 · Version : [V1.0.0](#version-100)
Commit : [`c970275ddefd`](https://github.com/darkelle24/DevBlueprint/commit/c970275ddefd84d2379b1b7656e4dc982bca85e5)

### Résumé

Le déploiement auto-hébergé de la 1.0.0 est enregistré sans lui
attribuer de qualification ni de publication.

### 🐛 Corrections

- 🐛 fix(release, changelog): Vérifier la qualification au tag,
  conserver les bornes Git des releases et isoler les changements non publiés.
- 🐛 fix(ci, copier): Contrôler la cohérence en CI et préserver le
  registre et les personnalisations des projets enfants.

### Références et traçabilité

**📚 Documentation :**

- [Guide de gestion des versions](<docs/guides/GUIDE-010-gestion-des-versions.md>)

<!-- blueprint:commit 53ff4cf205411fd71b059801669c25e81b029d9c -->
## 📝 docs(guides): Améliorer le parcours de démarrage

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`53ff4cf20541`](https://github.com/darkelle24/DevBlueprint/commit/53ff4cf205411fd71b059801669c25e81b029d9c)

### Résumé

Le README oriente vers les tutoriels et les guides de référence couvrent
l’installation, la documentation et les workflows de maintenance.
Sujet Git d’origine : `📖 docs(guides): améliorer le parcours de démarrage`.

### 📝 Guides et documentation

- 📝 docs(guides): Ajouter un tutoriel de premier projet et des étapes
  pour créer, relier et valider des documents.
- 📝 docs(guides): Clarifier l’installation, la mise à jour et les outils
  de validation dans les guides utilisateur et bootstrap.
- 📝 docs(readme): Réorganiser les liens vers les guides de démarrage,
  de contribution et de maintenance.

### Références et traçabilité

**📚 Documentation :**

- [Tutoriel documentaire](docs/guides/documentation.md#ajouter-et-relier-un-document)
- [Guide du premier projet](<docs/guides/GUIDE-012-premier-projet.md>)

<!-- blueprint:commit 845a2c783c221909301ac91832d233e19940da7e -->
## 📝 docs(migration): Rattacher la preuve de reprise à main

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`845a2c783c22`](https://github.com/darkelle24/DevBlueprint/commit/845a2c783c221909301ac91832d233e19940da7e)

### Résumé

La preuve de reprise ne dépend plus de l’ancienne branche candidate.

### 📝 Documentation

- 📝 docs(migration): Consigner l’essai rejoué sous Windows à partir
  du commit de migration conservé dans l’historique de `main`.

### Références et traçabilité

**📚 Documentation :**

- [Guide de bootstrap](docs/guides/bootstrap.md#vérifications-sous-windows)

<!-- blueprint:commit e51d8d77ee58d415db9a981792152c339315c45b -->
## 🐛 fix(socle, ci): Adopter le socle 1.0.0 et rétablir les contrôles

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`e51d8d77ee58`](https://github.com/darkelle24/DevBlueprint/commit/e51d8d77ee58d415db9a981792152c339315c45b)

### Résumé

Le dépôt auto-hébergé utilise le socle 1.0.0 et la CI valide
l’historique du candidat avec la CLI correspondante.

### 🐛 Socle et validation

- 🐛 fix(socle): Migrer le verrou, les schémas et les Skills avec Copier
  tout en préservant les réglages VS Code et les workflows personnalisés.
- 🐛 fix(ci): Valider la chaîne de premiers parents du candidat sans
  modifier l’arbre de fusion testé dans une pull request.

### ✅ Tests

- ✅ test(integration): Vérifier la préservation des personnalisations,
  la compatibilité des modules et le clone superficiel sous Windows.

### 📝 Documentation

- 📝 docs(migration): Décrire la reprise depuis le commit de sauvegarde
  et préciser le chemin du template pour un projet enfant.

### Références et traçabilité

**📚 Documentation :**

- [Guide de bootstrap](docs/guides/bootstrap.md)

<!-- blueprint:commit fa9fdd2d1cdcd927271a34328c92777667a2a03a -->
## 🔧 chore(git): Ignorer les worktrees de développement

Date : 2026-12-03 · Version : [V1.0.0](#version-100)
Commit : [`fa9fdd2d1cdc`](https://github.com/darkelle24/DevBlueprint/commit/fa9fdd2d1cdcd927271a34328c92777667a2a03a)

### Résumé

Les copies de travail locales ne polluent plus le statut du dépôt.

### 🔧 Configuration Git

- 🔧 chore(git): Ajouter `.worktrees` à la liste des chemins ignorés.

<!-- blueprint:commit 3102175e092a2ecda37bdead43962639fd3670bf -->
## 📝 docs(audit): Consigner le contre-audit Elephant Goldfish de la 1.0.0

Date : 2026-12-01 · Version : [V1.0.0](#version-100)
Commit : [`3102175e092a`](https://github.com/darkelle24/DevBlueprint/commit/3102175e092a2ecda37bdead43962639fd3670bf)

### Résumé

REV-010 conserve le verdict bloqué de la revue du candidat et ses preuves.

### 📝 Documentation

- 📝 docs(audit): Ajouter les blocages de CI, de migration et de qualification
  de M01, puis relier le rapport à la documentation de release.

### Références et traçabilité

**🔍 Audits et revues :**

- [Contre-audit REV-010](<docs/reviews/REV-010-contre-audit-devblueprint-1-0-0.md>)

<!-- blueprint:commit 2d6387e9875b742f630fb89bfccc395da5c376c1 -->
---

<!-- markdownlint-disable-next-line MD033 -->
<a id="version-1.0.0"></a>

## Version 1.0.0

[← Version précédente : V0.1.2](changelog/CHANGELOG-V0.md#version-012) · **Version actuelle**

Date : 2026-12-01 · Version : [V1.0.0](#version-100)
Commit : [`2d6387e9875b`](https://github.com/darkelle24/DevBlueprint/commit/2d6387e9875b742f630fb89bfccc395da5c376c1)

<!-- markdownlint-disable-next-line MD036 -->
**Changement de version : 0.1.2 → 1.0.0**

### Résumé de la version

- 💥 feat(socle)!: Consolider la distribution Copier, les modules verrouillés
  et la documentation de la première génération.
- 💥 feat(release)!: Rattacher la roadmap, OpenSpec et les preuves
  de compatibilité à la préparation des versions.
- 💥 feat(version)!: Déclarer 1.0.0 comme candidat de M01 et préparer
  la migration obligatoire du socle 0.1.2.

#### Résumé

La métadonnée du paquet Python déclare le candidat 1.0.0.

#### 💥 Version du produit

- 💥 feat(version)!: Passer le numéro du paquet Python à 1.0.0.

#### Compatibilité et migration

Le **BREAKING CHANGE** concerne les opérations de la CLI sur un verrou
de socle 0.1.2. Utiliser le parcours Copier de transition.

#### Références et traçabilité

**📚 Documentation :**

- [Guide de migration](docs/guides/bootstrap.md#transition-du-socle-012-vers-100)

<!-- blueprint:end -->
