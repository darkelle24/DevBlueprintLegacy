---
moved_from:
  path: docs/roadmap/M04/F10/PROMPT.md
  sha256: e5e05f174b2959eb78954d5c56aa069d726144ad3fb965019c141e8c93ea8177
status: draft
tags: []
relations: []
schema_version: 1
id: M004-F010:PROMPT
type: prompt
owner: M004-F010
title: Prompt de normalisation des références du changelog
summary: Prompt de normalisation des références du changelog
created_on: '2026-12-04'
---

# DevBlueprint — Amélioration des références et de la traçabilité du changelog

## 1. Objectif

Modifier le moteur de génération et de gestion du changelog de DevBlueprint afin d'améliorer la lisibilité, la classification et la traçabilité des références documentaires associées aux modifications du projet.

Actuellement, les références sont affichées avec des intitulés génériques tels que `Référence 1`, `Référence 2`, etc.

Ce fonctionnement doit être remplacé par un système automatique utilisant les véritables noms des fichiers et une classification par catégorie documentaire.

## 2. Modification de l'affichage

Remplacer les intitulés génériques par le nom réel du fichier ciblé, extension comprise.

Conserver les liens Markdown relatifs permettant d'accéder directement aux fichiers.

Regrouper automatiquement les références dans des sous-catégories correspondant à leur nature.

Prévoir notamment les catégories suivantes :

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

Cette liste constitue une proposition initiale. Vérifier les types de documents réellement présents dans DevBlueprint et adapter les catégories à son architecture.

Ne pas afficher les catégories vides.

Si deux fichiers possèdent le même nom, ajouter suffisamment d'informations sur leur dossier parent pour permettre de les différencier.

## 3. Classification automatique des références

La classification et le formatage doivent être entièrement réalisés par le programme, sans intervention d'une IA.

Le programme doit déterminer la catégorie d'un fichier en utilisant, par ordre de priorité :

1. Les métadonnées structurées du fichier, lorsqu'elles sont disponibles.
2. Son emplacement dans l'arborescence du projet.
3. Les conventions de nommage du fichier.
4. Une catégorie par défaut si aucune classification fiable n'est possible.

Centraliser les règles de classification afin de faciliter leur maintenance et l'ajout de nouveaux types de documents.

Éviter de disperser des règles de classification dans plusieurs parties du code.

Le résultat doit être déterministe : les mêmes références doivent toujours produire le même affichage, dans le même ordre.

## 4. Compatibilité avec la nouvelle organisation de la roadmap

Prendre en compte la nouvelle organisation documentaire de DevBlueprint reposant notamment sur :

- Les dossiers de jalons M.
- Les dossiers de fonctionnalités F.
- Les fichiers de définition des jalons et fonctionnalités.
- Les prompts de développement.
- Les rapports d'audit.
- Les rapports de tests.
- Les documents de conception et de décision.

Le moteur doit pouvoir distinguer plusieurs types de fichiers présents dans un même dossier de fonctionnalité.

Ne pas créer de nouvelle dépendance à OpenSpec, puisque celui-ci doit être remplacé par le système documentaire interne de DevBlueprint.

Les anciennes références OpenSpec doivent néanmoins rester correctement traitées en tant que références historiques. Ne pas supprimer arbitrairement ces références ni inventer de nouvelles destinations.

## 5. Migration automatique du changelog existant

Analyser le format actuel du changelog et déterminer si sa migration peut être réalisée automatiquement par le programme.

Privilégier fortement une migration automatisée plutôt qu'une modification manuelle par l'IA.

Créer ou étendre une commande du CLI permettant de normaliser les références des anciennes entrées du changelog.

Cette commande devra notamment :

- Parcourir l'ensemble des entrées historiques.
- Identifier les blocs de références existants.
- Remplacer les intitulés génériques par les noms des fichiers.
- Classifier et regrouper les références.
- Supprimer les doublons strictement identiques.
- Conserver les destinations originales des liens.
- Préserver les intitulés personnalisés pertinents déjà présents.
- Détecter les références cassées ou ambiguës.
- Produire un rapport synthétique de migration.

La migration ne doit modifier aucune autre information historique.

Préserver notamment les dates, les versions, les identifiants Git, les descriptions des modifications, les liens entre versions et l'ordre des entrées.

Prévoir un mode de simulation `dry-run` permettant de visualiser les modifications avant leur application.

La migration doit être idempotente : plusieurs exécutions successives ne doivent pas entraîner de modifications supplémentaires après la première migration réussie.

Si certaines entrées ne peuvent pas être traitées automatiquement de manière fiable, les conserver intactes et les signaler dans le rapport. Une intervention manuelle ne doit être envisagée que pour ces exceptions.

## 6. Réduction de la consommation de tokens

Respecter le principe fondamental de DevBlueprint : toute opération pouvant être réalisée de manière fiable par un algorithme doit être confiée au programme plutôt qu'à l'IA.

L'IA doit uniquement fournir les informations nécessaires à la création d'une entrée de changelog, notamment les chemins des références pertinentes.

Le programme doit gérer automatiquement :

- La récupération des noms de fichiers.
- La classification des références.
- Le regroupement par catégorie.
- Le tri.
- La déduplication.
- Le formatage Markdown.
- La validation des liens.
- L'insertion dans le changelog.
- La normalisation des anciennes entrées.

Ne pas transmettre inutilement l'intégralité du changelog à l'IA.

Les commandes doivent retourner par défaut un résultat synthétique, avec un mode détaillé optionnel pour le diagnostic.

## 7. Extensibilité et exploitation future

La classification ne doit pas reposer uniquement sur les titres Markdown ou les emojis utilisés pour l'affichage.

Prévoir une représentation structurée interne des références, permettant notamment d'identifier :

- Le chemin du fichier.
- Son nom.
- Sa catégorie documentaire.
- Son identifiant documentaire, lorsqu'il existe.
- Le jalon ou la fonctionnalité associés, lorsque cette information est disponible.

Cette représentation doit permettre à de futurs logiciels, interfaces web ou outils de visualisation d'exploiter les références sans devoir interpréter visuellement le Markdown.

Le Markdown constitue une représentation destinée à la lecture humaine, et non l'unique modèle de données du moteur.

Réutiliser les mécanismes structurés existants de DevBlueprint plutôt que de créer un second système documentaire concurrent.

## 8. Tests et validation

Ajouter des tests automatisés couvrant au minimum :

- La génération des noms de fichiers.
- La classification automatique.
- Les catégories inconnues.
- Les fichiers portant le même nom.
- Les chemins contenant des espaces ou des caractères spéciaux.
- Les références en double.
- Les références cassées.
- Les anciennes références OpenSpec.
- Les documents de la nouvelle roadmap.
- La migration du changelog historique.
- L'idempotence de la migration.
- La préservation des autres informations du changelog.
- La compatibilité avec les mécanismes de commit, de merge et de publication des versions.

Exécuter également les tests existants du moteur de changelog afin de détecter toute régression.

## 9. Réalisation et traçabilité

Commencer par analyser l'implémentation actuelle avant de modifier le code.

Réutiliser au maximum les composants existants et éviter les refactorisations sans rapport avec cette fonctionnalité.

Mettre à jour la documentation, les templates et les instructions destinées aux agents IA concernés.

Enregistrer le prompt, les résultats des tests et le rapport d'audit dans les emplacements prévus par le système documentaire de DevBlueprint.

Effectuer une simulation de la migration, vérifier son résultat, puis appliquer automatiquement la migration au changelog actuel si les contrôles sont satisfaisants.

À la fin de l'intervention, fournir un bilan indiquant :

- Les modifications réalisées.
- Les règles de classification retenues.
- Le nombre de références migrées automatiquement.
- Les éventuelles références nécessitant une intervention manuelle.
- Les résultats des tests.
- Les éventuelles limitations restantes.

Respecter les conventions Git, Gitmoji, de changelog et de traçabilité déjà définies dans DevBlueprint.
