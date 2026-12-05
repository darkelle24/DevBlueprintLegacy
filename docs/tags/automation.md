---
schema_version: 1
id: TAG-automation
type: tag
name: automation
title: Automation
summary: ''
---

# Automation

## Description

Opérations fiables confiées aux commandes et scripts DevBlueprint.

<!-- blueprint:tag-index:start -->
<!-- blueprint:generated sha256=16f2e191ff7c9e0f0b54175a2c02788567f5d10a8b3c341ac0a057dcb2b613dc -->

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
- [DEC-007-reuse-first](../decisions/DEC-007-reuse-first.md)
  Évaluer les outils existants avant de développer une solution interne.
- [DEC-009-capability-adaptive](../decisions/DEC-009-capability-adaptive.md)
  Ajuster les modes et le contexte aux capacités vérifiées et au risque.

### Discussions

- [DISC-001-vision-produit-de-devblueprint](../discussions/DISC-001-vision-produit-de-devblueprint.md)
  Finalité, principes et limites du socle DevBlueprint.

### Guides

- [GUIDE-008-migrer-vers-les-fondations-v0-1](../guides/GUIDE-008-migrer-vers-les-fondations-v0-1.md)
  Vérifier le plan Copier, les outils verrouillés et les personnalisations.
- [GUIDE-009-securite-du-contexte-et-des-permissions](../guides/GUIDE-009-securite-du-contexte-et-des-permissions.md)
  Préparer des références bornées et contrôler les permissions effectives.
- [GUIDE-011-espace-developpement-distant](../guides/GUIDE-011-espace-developpement-distant.md)
  Déploiement, connexion, diagnostic et récupération d'un espace Docker pour
  Codex et Hermes.
- [GUIDE-012-premier-projet](../guides/GUIDE-012-premier-projet.md)
  Installer la CLI, générer un projet et réussir sa première validation.

### Références

- [REF-002-cloture-de-la-v0-1](../reference/REF-002-cloture-de-la-v0-1.md)
  Preuves, écarts et travaux de clôture des fondations DevBlueprint.

### Audits et revues

- [documentation-network](../reviews/documentation-network.md)
  Revue locale du moteur Markdown, des intégrations et des performances sur
  Windows.
- [REV-006-validation-des-fondations-adaptatives-v0-1](../reviews/REV-006-validation-des-fondations-adaptatives-v0-1.md)
  Consigner l’implémentation, ses preuves et les vérifications restantes.
- [REV-007-espaces-developpement-distants](../reviews/REV-007-espaces-developpement-distants.md)
  Constats et preuves de qualification du module remote-workspace avant
  intégration.

<!-- blueprint:tag-index:end -->
