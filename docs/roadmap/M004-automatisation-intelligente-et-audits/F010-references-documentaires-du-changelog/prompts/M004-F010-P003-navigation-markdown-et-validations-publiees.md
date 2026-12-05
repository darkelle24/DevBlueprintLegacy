---
moved_from:
  path: docs/roadmap/M04/F10/requests/REQ-D43156434C214411.md
  sha256: b2adbb300aa327c02830336b4be2b02bd13ee6704f7e3da811963edc839f7a62
status: draft
tags: []
relations:
- type: relates_to
  target: M004-F010
schema_version: 1
id: M004-F010:REQ-D43156434C214411
type: request
owner: M004-F010
title: Navigation Markdown et validations publiées
summary: Navigation Markdown et validations publiées
created_on: '2026-12-04'
---

# Navigation Markdown et validations publiées

## Demande originale

~~~~markdown
# DevBlueprint — Amélioration du moteur de changelog, de la navigation et de la traçabilité des versions

## 1. Objectifs

Améliorer le moteur de génération et de gestion du changelog de DevBlueprint sur trois axes :

- Améliorer la présentation et la classification des références documentaires.
- Corriger la navigation entre les versions pour garantir sa compatibilité avec GitHub et VS Code.
- Associer automatiquement les publications de versions aux jalons M et aux fonctionnalités F réellement validés.

L'ensemble de ces opérations doit être réalisé au maximum par le programme, sans intervention manuelle de l'IA et sans consommation inutile de tokens.

Commencer par analyser l'implémentation actuelle, les conventions documentaires, le fonctionnement de la roadmap et les mécanismes de publication des versions.

Réutiliser les composants existants autant que possible.

## 2. Amélioration des références documentaires

Remplacer les intitulés génériques actuellement utilisés dans le changelog, tels que `Référence 1`, `Référence 2`, etc., par les véritables noms des fichiers, extension comprise.

Conserver les destinations originales des liens Markdown.

Regrouper automatiquement les références dans des sous-catégories correspondant à leur nature.

Prévoir notamment :

- 🎯 Jalons
- 🚀 Fonctionnalités
- 📝 Prompts
- 🔍 Audits
- 🧪 Tests et rapports de tests
- 🏗️ Conception et architecture
- 📋 Spécifications
- 📚 Documentation
- 📐 Décisions techniques
- 🔄 Guides de migration
- 🔗 Autres références

Adapter cette liste aux véritables types documentaires présents dans DevBlueprint.

Ne jamais afficher de catégorie vide.

Si plusieurs fichiers portent le même nom, ajouter suffisamment d'informations sur leur dossier parent pour permettre de les différencier.

## 3. Classification automatique

La classification des références doit être déterministe et entièrement effectuée par le programme.

Utiliser par ordre de priorité :

1. Les métadonnées structurées du document.
2. Son emplacement dans l'arborescence.
3. Les conventions de nommage.
4. Une catégorie par défaut.

Centraliser les règles de classification.

Prendre en compte la nouvelle organisation documentaire de DevBlueprint :

- Dossiers de jalons M.
- Dossiers de fonctionnalités F.
- Fichiers de définition des M et F.
- Prompts.
- Audits.
- Rapports de tests.
- Documents de conception.
- Décisions techniques.

Ne créer aucune nouvelle dépendance à OpenSpec.

Les anciennes références OpenSpec doivent être préservées lorsqu'elles sont pertinentes. Si des documents ont été déplacés dans le nouveau système documentaire, utiliser uniquement les correspondances de migration vérifiables.

Ne jamais inventer une destination de remplacement.

## 4. Association des versions aux jalons et fonctionnalités

Lors de la publication d'une version mineure ou majeure, le moteur doit automatiquement identifier les jalons et fonctionnalités dont la validation est associée à cette publication.

Ajouter deux sections dédiées dans l'en-tête de la version :

### 🎯 Jalons validés

Pour chaque jalon validé, afficher :

- Son identifiant M.
- Son titre officiel.
- Un lien Markdown vers son fichier de définition.
- Le nombre de fonctionnalités validées par rapport au nombre total de fonctionnalités, lorsque cette information est disponible.

### 🚀 Fonctionnalités validées

Pour chaque fonctionnalité validée, afficher :

- Son identifiant F.
- Son titre officiel.
- Un lien Markdown vers son fichier de définition.
- L'identifiant et le titre du jalon parent, le cas échéant.
- Un lien vers le fichier du jalon parent.

Si plusieurs fonctionnalités appartiennent au même jalon, envisager leur regroupement sous ce jalon afin d'améliorer la lisibilité et d'éviter les répétitions inutiles.

Ne pas afficher les sections vides.

Ces sections doivent être placées après le résumé de la version et avant le détail des modifications.

## 5. Règles d'association aux versions

Ne pas imposer de correspondance artificielle entre les versions et la roadmap.

Une version mineure peut notamment :

- Valider une seule fonctionnalité.
- Valider plusieurs fonctionnalités.
- Terminer un jalon.
- Apporter une évolution ciblée sans clôturer de jalon.

Une version majeure peut notamment :

- Valider un ou plusieurs jalons.
- Valider plusieurs fonctionnalités appartenant à différents jalons.
- Regrouper un ensemble important d'évolutions.

Respecter les conventions de versioning existantes de DevBlueprint.

Ne pas attribuer à l'avance un numéro de version mineure à une fonctionnalité.

Ne pas déclencher automatiquement une version majeure uniquement parce qu'un jalon est terminé.

Le système doit décrire les fonctionnalités et jalons effectivement livrés, et non décider artificiellement du changement de version.

## 6. Détermination automatique des M et F concernés

Le programme doit récupérer les informations depuis les sources de vérité existantes :

- Métadonnées de la roadmap.
- États de validation des jalons et fonctionnalités.
- Historique Git.
- Registre des publications.
- Associations structurées entre modifications, commits, jalons et fonctionnalités.
- Rapports de validation, lorsque nécessaires.

Privilégier les données structurées et les événements de validation enregistrés plutôt que l'analyse approximative des messages de commit.

Identifier les éléments validés depuis la précédente publication pertinente et effectivement intégrés dans la version publiée.

Ne pas associer une fonctionnalité à une version uniquement parce qu'un commit la mentionne.

Ne jamais présenter comme validé un élément simplement commencé, modifié ou partiellement implémenté.

Ne pas répéter comme nouvellement validé un élément déjà enregistré dans une version précédente.

Gérer correctement les fonctionnalités rouvertes, corrigées ou validées de nouveau, en distinguant ces événements de leur première validation.

Si les données disponibles sont insuffisantes ou contradictoires, signaler le problème au lieu d'inventer une association.

## 7. Conservation historique des associations

Les associations entre versions, jalons et fonctionnalités doivent être enregistrées durablement lors de la publication.

Une modification ultérieure de la roadmap ne doit pas modifier rétroactivement les informations historiques d'une version publiée.

Conserver, dans les structures existantes ou dans une extension cohérente de celles-ci :

- Le numéro de version.
- La date de publication.
- L'identifiant Git de publication.
- Les identifiants des M et F associés.
- Leurs titres au moment de la publication.
- Leurs chemins documentaires.
- Leurs relations hiérarchiques.
- Leur état de validation au moment de la publication.

Prévoir si nécessaire un mécanisme de résolution des chemins permettant de conserver des liens fonctionnels lorsqu'un document est déplacé.

Ne pas créer un second registre concurrent si DevBlueprint possède déjà un registre de publication adapté.

## 8. Correction des ancres et de la navigation Markdown

Analyser le système actuel de génération des ancres et identifier la cause des problèmes de navigation dans VS Code.

Garantir autant que possible la compatibilité avec :

- GitHub.
- L'aperçu Markdown natif de VS Code.
- L'extension Markdown Preview Github Styling.
- Les autres lecteurs Markdown courants.

Privilégier les ancres natives générées à partir des titres Markdown.

Éviter de dépendre exclusivement des ancres HTML personnalisées.

Centraliser la génération des ancres et des liens dans le programme.

Gérer automatiquement :

- Le lien vers la version précédente.
- Le lien vers la version suivante.
- Le lien depuis la section de version actuelle.
- Les liens du sommaire.
- Les caractères spéciaux.
- Les numéros de version.
- Les collisions entre ancres.
- Les destinations inexistantes.
- La rétrocompatibilité des anciennes ancres lorsque nécessaire.

Vérifier notamment les collisions possibles entre des numéros de version différents après normalisation de la ponctuation.

Ne nécessiter aucune extension supplémentaire ni modification des paramètres de sécurité de VS Code.

## 9. Normalisation automatique du changelog historique

Créer ou étendre une commande permanente du CLI permettant de normaliser le changelog.

Exemple de commande, à adapter aux conventions du CLI existant :

`devblueprint changelog normalize`

Cette commande doit pouvoir :

- Remplacer les intitulés génériques des références.
- Classifier et regrouper les références.
- Supprimer les doublons strictement identiques.
- Corriger les ancres.
- Régénérer les liens de navigation.
- Corriger les liens documentaires lorsque leur nouvelle destination est connue avec certitude.
- Ajouter les associations M et F aux anciennes versions lorsque celles-ci peuvent être retrouvées de manière fiable.
- Détecter les références cassées et les associations ambiguës.
- Produire un rapport synthétique.

Prévoir une option `--dry-run`.

La normalisation doit être idempotente.

Ne pas modifier les dates, les identifiants Git, les descriptions des modifications, les numéros de version, les résumés historiques ou l'ordre des entrées.

Pour les anciennes versions, ne jamais utiliser l'état actuel de la roadmap comme preuve suffisante de l'état historique d'une fonctionnalité.

Si une association historique ne peut pas être reconstituée de manière fiable, ne pas l'ajouter et signaler cette limitation.

Privilégier une migration automatique complète. Réserver les interventions manuelles aux exceptions réellement impossibles à résoudre par le programme.

## 10. Exploitation future par des logiciels et interfaces web

Le Markdown doit rester lisible par un humain, mais ne doit pas constituer l'unique représentation des données.

Les informations doivent pouvoir être exploitées par de futurs logiciels, API, interfaces web ou tableaux de bord sans devoir interpréter visuellement les titres, emojis ou blocs Markdown.

Prévoir une représentation structurée permettant notamment de récupérer :

- Les versions.
- Les relations entre versions.
- Les commits associés.
- Les jalons validés par version.
- Les fonctionnalités validées par version.
- Les relations entre jalons et fonctionnalités.
- Les références documentaires.
- Les catégories documentaires.
- Les résultats de validation disponibles.

Respecter les schémas de métadonnées et les sources de vérité existants.

Le rendu Markdown doit être produit à partir de ces informations structurées autant que le permet l'architecture existante.

## 11. Réduction de la consommation de tokens

Respecter le principe fondamental de DevBlueprint : toute opération pouvant être réalisée de manière fiable par un algorithme doit être confiée au programme plutôt qu'à l'IA.

L'IA ne doit pas avoir à :

- Relire l'intégralité du changelog.
- Générer manuellement les ancres.
- Construire manuellement les liens de navigation.
- Classifier chaque fichier.
- Retrouver manuellement les titres des M et F.
- Réécrire les anciennes versions.
- Formater manuellement les sections de publication.
- Déterminer des associations déjà disponibles dans les métadonnées.

L'IA doit uniquement fournir les informations qui nécessitent réellement son intervention, comme les descriptions des modifications ou le résumé de publication lorsqu'ils ne sont pas déjà disponibles.

Le programme doit récupérer les données, effectuer les contrôles, générer le rendu et mettre à jour le changelog.

Les commandes doivent retourner par défaut un résultat synthétique, avec un mode détaillé optionnel.

## 12. Intégration au processus de publication

Intégrer ces évolutions aux mécanismes existants de gestion des commits, merges et publications.

Lors d'un changement de version, le programme doit notamment :

1. Vérifier les prérequis et les audits de publication.
2. Identifier les changements intégrés depuis la version précédente.
3. Identifier les M et F validés associés à la publication.
4. Enregistrer les associations historiques.
5. Générer l'en-tête de la version.
6. Insérer le résumé de publication.
7. Générer les sections des M et F validés.
8. Générer les références documentaires.
9. Actualiser les ancres et les liens de navigation.
10. Vérifier la cohérence du résultat.

Préserver les conventions Gitmoji, les liens vers les commits, les règles de merge et les conventions de versioning existantes.

## 13. Tests automatisés

Ajouter des tests couvrant au minimum :

- La classification des références.
- Les noms de fichiers identiques.
- Les chemins contenant des caractères spéciaux.
- Les références en double.
- Les références cassées.
- Les anciennes références OpenSpec.
- Les versions mineures sans jalon validé.
- Les versions majeures avec plusieurs jalons.
- Les fonctionnalités appartenant à différents jalons.
- Les fonctionnalités déjà publiées.
- Les fonctionnalités rouvertes.
- Les fonctionnalités partiellement validées.
- Les données historiques manquantes.
- La modification ultérieure de la roadmap.
- La conservation des associations historiques.
- Les collisions entre ancres Markdown.
- Les liens vers les versions précédentes et suivantes.
- La première et la dernière version.
- La migration du changelog historique.
- L'idempotence de la normalisation.
- La préservation des données historiques.
- La compatibilité avec les commits, merges et publications.

Effectuer si possible une validation réelle dans GitHub et dans l'aperçu Markdown de VS Code avec Markdown Preview Github Styling.

Distinguer explicitement les validations réellement exécutées des validations restant à effectuer.

## 14. Réalisation et traçabilité

Analyser l'architecture actuelle avant toute modification.

Éviter les refactorisations sans rapport avec cette fonctionnalité.

Mettre à jour :

- La documentation.
- Les templates.
- Les schémas de métadonnées concernés.
- Les instructions destinées aux agents IA.
- Les Skills existants concernés.
- Les mécanismes de publication et de normalisation.

Enregistrer le prompt, les résultats des tests et le rapport d'audit dans les emplacements prévus par le système documentaire de DevBlueprint.

Exécuter une simulation de la migration historique, analyser son résultat puis appliquer automatiquement les corrections dont la fiabilité est démontrée.

Fournir un bilan final précisant :

- Les modifications réalisées.
- Les règles de classification retenues.
- Le mécanisme de navigation Markdown utilisé.
- Le mécanisme d'association des versions aux M et F.
- Le nombre de références migrées.
- Le nombre de versions historiques enrichies.
- Les éventuelles associations impossibles à retrouver.
- Les résultats des tests et des audits.
- Les éventuelles limitations restantes.

Respecter toutes les conventions existantes de DevBlueprint.
~~~~

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=2a76cd91c07029258a79d93b05c9f67089c286296fb692ee55d05e34f5664da3 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Associé à | [M004-F010](../M004-F010.md) |

<!-- blueprint:relations:end -->
