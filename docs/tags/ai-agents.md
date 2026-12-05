---
schema_version: 1
id: TAG-ai-agents
type: tag
name: ai-agents
title: Ai Agents
summary: ''
---

# Ai Agents

## Description

Intégration des agents IA, choix des outils et gestion de leur contexte.

<!-- blueprint:tag-index:start -->
<!-- blueprint:generated sha256=14b78fa52415e5d799063d00b2aed0e3b7cdec589bd8d572d223e25de7c4961a -->

## Documents associés

### Design

- [roadmap](../design/roadmap.md)
  Vision, générations M001 à M008 et correspondance avec les cycles historiques.
- [DES-002-architecture-cible-des-extensions](../design/DES-002-architecture-cible-des-extensions.md)
  Contrats proposés pour les modules, les agents, les workflows et la
  maintenance.
- [DES-003-espaces-developpement-distants](../design/DES-003-espaces-developpement-distants.md)
  Exécution des opérations de développement par MCP dans un conteneur Docker
  dédié.
- [DES-109-moteur-universel-de-tests](../design/DES-109-moteur-universel-de-tests.md)
  Architecture et qualification du futur module testing.
- [DES-110-cycle-de-d-veloppement-natif](../design/DES-110-cycle-de-d-veloppement-natif.md)
  Dossiers de fonctionnalité, reprise et transition hors OpenSpec.

### Décisions

- [deterministic-automation](../decisions/deterministic-automation.md)
  Réserver l’inférence aux décisions sémantiques et réduire le contexte chargé
  par les agents.
- [DEC-006-skills-first](../decisions/DEC-006-skills-first.md)
  Distribuer des compétences spécialisées à charger selon la tâche.
- [DEC-008-generalist-first](../decisions/DEC-008-generalist-first.md)
  Privilégier une session généraliste et justifier les séparations de travail.
- [DEC-009-capability-adaptive](../decisions/DEC-009-capability-adaptive.md)
  Ajuster les modes et le contexte aux capacités vérifiées et au risque.

### Discussions

- [DISC-001-vision-produit-de-devblueprint](../discussions/DISC-001-vision-produit-de-devblueprint.md)
  Finalité, principes et limites du socle DevBlueprint.

### Guides

- [documentation — guides](../guides/documentation.md)
  Rechercher les documents, entretenir les pages thématiques et vérifier la
  synchronisation.
- [GUIDE-006-skills-et-workflows-devblueprint](../guides/GUIDE-006-skills-et-workflows-devblueprint.md)
  Créer une Skill, l’enregistrer et composer des étapes validables.
- [GUIDE-007-preparer-une-session-codex-hermes-ou-locale](../guides/GUIDE-007-preparer-une-session-codex-hermes-ou-locale.md)
  Choisir un mode, un profil et des références avec les commandes locales.
- [GUIDE-009-securite-du-contexte-et-des-permissions](../guides/GUIDE-009-securite-du-contexte-et-des-permissions.md)
  Préparer des références bornées et contrôler les permissions effectives.
- [GUIDE-011-espace-developpement-distant](../guides/GUIDE-011-espace-developpement-distant.md)
  Déploiement, connexion, diagnostic et récupération d'un espace Docker pour
  Codex et Hermes.

### Références

- [REF-002-cloture-de-la-v0-1](../reference/REF-002-cloture-de-la-v0-1.md)
  Preuves, écarts et travaux de clôture des fondations DevBlueprint.

### Audits et revues

- [REV-006-validation-des-fondations-adaptatives-v0-1](../reviews/REV-006-validation-des-fondations-adaptatives-v0-1.md)
  Consigner l’implémentation, ses preuves et les vérifications restantes.
- [REV-007-espaces-developpement-distants](../reviews/REV-007-espaces-developpement-distants.md)
  Constats et preuves de qualification du module remote-workspace avant
  intégration.

<!-- blueprint:tag-index:end -->
