---
status: draft
tags: []
relations:
- type: relates_to
  target: REV-011
schema_version: 1
id: PRM-B5708DFDDA6FD233096E2A50654B6670FE0880A73D687991FBC32BAD9C9839C7
type: prompt
owner: M009
title: Intégration du plan de stabilisation issu de REV-011
summary: Intégration du plan de stabilisation issu de REV-011
created_on: '2026-12-06'
sequence: 1
prompt_role: original
source_sha256: 357b6729cd267b5accd3743c0ebfe70bfeaa6768b7d3bc5e6bbf9729e964b726
origin: user
scopes:
- M009
---

# DevBlueprint — Intégration du plan de stabilisation issu de REV-011

## 1. Objectif

Intégrer dans la roadmap de DevBlueprint l'ensemble des corrections, optimisations et améliorations identifiées dans le rapport :

`REV-011-audit-architecture-code-et-documentation.md`

L'objectif est de préparer un cycle de stabilisation, de sécurisation et d'optimisation du produit avant de reprendre le développement de nouvelles fonctionnalités importantes.

Cette mission concerne uniquement la planification, la documentation et la structuration de la roadmap.

**Ne commencer aucune implémentation des corrections.**

## 2. Méthode de travail

Utiliser les skills disponibles et adaptées à la mission, notamment :

- Ponytail.
- Ponytail Audit.
- Ponytail Review.
- Ponytail Debt.
- Advanced Delegation / Model Routing.
- DevBlueprint Development.
- Les skills internes de gestion de la roadmap, de documentation et de contexte.

Vérifier leurs disponibilités et leurs instructions réelles avant utilisation.

Appliquer les principes suivants :

- Privilégier les programmes déterministes aux opérations réalisées par une IA.
- Ne pas réinventer les mécanismes existants.
- Ne pas introduire de complexité inutile.
- Réutiliser les contrats, templates et commandes de DevBlueprint.
- Limiter la consommation de tokens.
- Charger les références et métadonnées avant les corps complets des documents.
- Déléguer uniquement les opérations pour lesquelles une IA supplémentaire apporte une réelle valeur.

L'agent principal reste responsable de la cohérence finale de la roadmap.

## 3. Analyse préalable

Avant toute modification :

1. Lire le rapport REV-011.
2. Examiner la roadmap actuelle.
3. Identifier les jalons, fonctionnalités et sous-tâches déjà existants.
4. Identifier les éventuels doublons avec les 29 constats.
5. Vérifier les dépendances avec les développements déjà planifiés.
6. Examiner les conventions de nommage et les schémas documentaires actuels.
7. Vérifier les instructions de gestion des prompts, audits, tests et références.
8. Vérifier les différences éventuelles entre la révision auditée et l'état actuel du dépôt.

Ne pas considérer automatiquement qu'un constat est toujours présent ou qu'il a déjà été corrigé.

Si un constat semble avoir été traité depuis l'audit, le signaler avec les preuves disponibles.

Ne pas rouvrir ni dupliquer inutilement une tâche déjà existante.

## 4. Organisation de la roadmap

Créer un jalon dédié à la stabilisation, sauf si un jalon existant correspond déjà précisément à cet objectif.

Nom proposé :

**Stabilisation et optimisation du socle**

Attribuer les identifiants en utilisant les mécanismes existants de DevBlueprint.

Organisation souhaitée :

- Un jalon M pour le cycle de stabilisation.
- Une fonctionnalité F par lot de travail.
- Une sous-tâche ST par constat d'audit.
- Des sous-tâches complémentaires pour la préparation et le contre-audit final.

Respecter la structure hiérarchique actuelle des dossiers M et F, ainsi que les conventions P et ST lorsqu'elles s'appliquent.

Les descriptions ajoutées aux noms des dossiers et fichiers doivent comporter au maximum 10 mots.

Utiliser les templates et métadonnées YAML existants. Ne pas créer un nouveau format documentaire.

Ne pas attribuer arbitrairement un numéro de version mineure ou majeure au jalon. Respecter la politique de versionnement existante.

## 5. Plan de réalisation obligatoire

Respecter l'ordre suivant. Les identifiants AUD correspondent aux constats du rapport REV-011.

### F — Préparation du cycle de stabilisation

- Vérifier l'index documentaire et le régénérer si nécessaire.
- Enregistrer les références vers REV-011.
- Identifier les tâches existantes et leurs éventuels recouvrements.
- Enregistrer les dépendances entre les corrections.
- Conserver les mesures de performance de référence.
- Définir les critères de validation du cycle.

Cette phase doit permettre de disposer d'une roadmap exploitable sans commencer les corrections techniques.

### F — Correction des régressions fonctionnelles

Priorité : P1.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 1 | AUD-001 | Restaurer la compatibilité des anciennes roadmaps | 18/100 |
| 2 | AUD-005 | Empêcher la création de fiches roadmap invalides | 38/100 |

Critères principaux :

- Corriger la cause commune des cinq tests en échec.
- Préserver la compatibilité avec les projets enfants.
- Vérifier les migrations Copier.
- Empêcher toute création de fiche ne respectant pas les contrats du projet.
- Ne pas supprimer la prise en charge des anciens formats sans décision explicite.

### F — Protection des fichiers et des données

Priorité : P1.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 3 | AUD-002 | Empêcher les pertes de fichiers liées aux collisions de casse | 47/100 |
| 4 | AUD-006 | Sécuriser la réécriture des configurations TOML | 54/100 |

Critères principaux :

- Valider les opérations avant toute écriture.
- Préserver les données initiales en cas d'échec.
- Tester les comportements sous Windows et Linux.
- Vérifier la validité des configurations après réécriture.
- Ne pas attendre la future mutualisation des mécanismes d'écriture pour corriger ces risques.

### F — Fiabilisation de Git, du changelog et des releases

Priorités : P1 et P2.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 5 | AUD-004 | Corriger les entrées de changelog sans scope | 39/100 |
| 6 | AUD-016 | Harmoniser la validation des trailers Git | 55/100 |
| 7 | AUD-003 | Préserver la validité des audits après archivage d'une majeure | 72/100 |
| 8 | AUD-015 | Gérer les redirections des preuves de release | 62/100 |
| 9 | AUD-017 | Clarifier les règles de qualification des sous-tâches | 66/100 |

Critères principaux :

- Garantir la cohérence des contrats entre commits, sessions Git et changelog.
- Préserver les SHA, références et preuves historiques.
- Vérifier le cycle complet d'une version majeure avec archivage.
- Continuer à rejeter les preuves réellement altérées.
- Ne pas réécrire arbitrairement l'historique.

Pour AUD-017, prévoir une décision produit préalable concernant le caractère obligatoire ou non de la clôture automatique des sous-tâches lors de la qualification.

Ne pas prendre cette décision à la place de l'utilisateur.

### F — Optimisation des performances

Priorités : P2 et P3.

Cette fonctionnalité doit volontairement être traitée avant les refactorisations architecturales importantes afin que les développements suivants bénéficient des optimisations.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 10 | AUD-027 | Protéger la compatibilité Git avec les chemins longs Windows | 38/100 |
| 11 | AUD-018 | Réduire les opérations Git redondantes | 67/100 |
| 12 | AUD-023 | Supprimer les calculs inutiles de setup | 21/100 |
| 13 | AUD-022 | Mutualiser les fonctions Git utilisées par les tests | 30/100 |

Conserver les mesures de référence du rapport :

- 56 commits de premier parent.
- 1 111 commandes Git pour `changelog status`.
- 124,890 secondes pour `changelog status`.
- 46 minutes et 32 secondes pour la suite de tests hors Docker et réseau.
- 2,910 secondes pour `--version`.
- 5,729 secondes pour `doc sync --check --changed`.
- 8,343 secondes pour `validate --contracts-only`.

Ces mesures sont issues de l'environnement Windows utilisé pour l'audit et ne doivent pas être considérées comme universelles.

Prévoir des benchmarks avant et après chaque optimisation significative.

Critères principaux :

- Réduire le nombre de processus Git.
- Supprimer les calculs redondants.
- Réutiliser les résultats déjà disponibles dans une même opération.
- Évaluer les performances sur plusieurs tailles d'historique.
- Préserver exactement les résultats fonctionnels.
- Ne pas introduire de cache persistant sans justification mesurée.
- Ne pas supprimer de tests dans le seul but d'améliorer artificiellement les performances.

AUD-027 doit être réalisé avant AUD-018.

### F — Optimisation du fonctionnement des IA

Priorités : P2 et P3.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 14 | AUD-012 | Unifier la résolution des identifiants documentaires | 23/100 |
| 15 | AUD-011 | Corriger la récupération des skills par MCP | 16/100 |
| 16 | AUD-014 | Corriger la pagination UTF-8 de MCP | 32/100 |
| 17 | AUD-024 | Réduire le contexte transmis aux IA | 50/100 |

Pour AUD-024, prévoir un fonctionnement privilégiant :

1. La demande de l'IA.
2. La sélection déterministe des ressources.
3. Le retour des identifiants, métadonnées, références et dépendances.
4. La sélection des documents réellement nécessaires.
5. Le chargement ciblé de leurs contenus.
6. L'exécution de la tâche.

Conserver la mesure de référence :

- Contexte de reprise : 33 451 octets.
- Corps documentaires : 26 341 octets.
- Contexte documentaire ciblé : 2 052 octets.

Ces parcours n'étant pas strictement équivalents, ne pas présenter leur différence comme une économie garantie.

Critères principaux :

- Réduire les informations inutiles transmises aux IA.
- Préserver l'accès aux sources complètes sur demande.
- Ne pas dupliquer les mécanismes de résolution documentaire.
- Préserver les identifiants, empreintes et références.
- Maintenir la compatibilité avec les consommateurs existants.
- Mesurer les tokens lorsque le tokenizer approprié est disponible.
- Ne pas confondre nombre d'octets et nombre de tokens.

AUD-012 doit précéder AUD-024.

### F — Portabilité et sécurité

Priorité : P2.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 18 | AUD-007 | Corriger les différences de casse des liens | 37/100 |
| 19 | AUD-008 | Corriger la profondeur de l'historique Git en CI | 24/100 |
| 20 | AUD-009 | Verrouiller les actions GitHub par SHA | 29/100 |
| 21 | AUD-010 | Vérifier l'intégrité de Lychee sous Linux | 55/100 |
| 22 | AUD-013 | Sécuriser la validation des chemins Docker sous Linux | 31/100 |

Critères principaux :

- Tester les différences de comportement entre Windows et Linux.
- Préserver la séparation des responsabilités entre workflows.
- Vérifier l'intégrité des exécutables avant leur utilisation.
- Respecter le principe du moindre privilège.
- Maintenir les protections existantes contre les publications involontaires.
- Ne pas activer les workflows de publication pendant les corrections.

AUD-009 doit être terminé avant toute activation de la publication des images.

### F — Simplification de l'architecture

Priorités : P2 et P3.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 23 | AUD-019 | Réduire les dépendances circulaires entre modules | 81/100 |
| 24 | AUD-028 | Harmoniser les garanties des mécanismes d'écriture | 72/100 |
| 25 | AUD-026 | Automatiser la comparaison du socle et du template | 55/100 |

Appliquer particulièrement les principes de Ponytail pour cette fonctionnalité.

Critères principaux :

- Réduire les dépendances inutiles.
- Supprimer les responsabilités réellement dupliquées.
- Préserver les API et contrats publics.
- Préserver la séparation entre le template source et le socle installé.
- Ne pas fusionner des modules uniquement pour réduire leur nombre.
- Ne pas introduire de framework, gestionnaire ou abstraction généraliste sans besoin démontré.
- Préférer les petites simplifications indépendantes aux refontes massives.
- Tester les comportements en cas d'échec partiel et de modification concurrente.
- Automatiser la comparaison du socle et du template en distinguant les divergences légitimes des anomalies.

AUD-019 doit tenir compte des corrections AUD-003, AUD-015 et AUD-018.

AUD-028 doit intervenir après AUD-002 et AUD-006.

### F — Nettoyage de la documentation et de la CI

Priorité : P3.

| Ordre | Constat | Objectif | Difficulté initiale |
|---|---|---|---:|
| 26 | AUD-020 | Retirer les recommandations actives obsolètes liées à OpenSpec | 25/100 |
| 27 | AUD-029 | Actualiser les informations de la roadmap | 22/100 |
| 28 | AUD-021 | Séparer les diagnostics des archives et documents actifs | 52/100 |
| 29 | AUD-025 | Supprimer les validations redondantes de la CI | 47/100 |

Critères principaux :

- Préserver les archives historiques.
- Ne pas modifier les preuves protégées.
- Éliminer les instructions actives obsolètes.
- Référencer les sources documentaires canoniques.
- Ne pas dupliquer les informations pouvant être obtenues automatiquement.
- Ne pas supprimer un contrôle CI sans démontrer son équivalence avec un contrôle conservé.
- Vérifier les règles de protection de branche concernées.
- Préserver les contrôles spécifiques aux projets enfants.

AUD-025 doit être réalisé après AUD-007, AUD-008 et AUD-021.

### F — Contre-audit et validation finale

Prévoir un contre-audit indépendant après réalisation des corrections.

Ce contre-audit devra comprendre :

- Une vérification individuelle des 29 constats.
- Une recherche des régressions introduites.
- Une revue de l'architecture avec Ponytail.
- Une revue de sécurité complémentaire.
- Des tests Windows.
- Des tests Linux.
- Des tests Docker.
- Une vérification des workflows GitHub Actions.
- Des tests d'installation des projets enfants.
- Des tests de mise à jour des projets enfants.
- Des tests des commits, changelogs et releases.
- Une vérification des mécanismes de reprise après erreur.
- Une comparaison des performances avant et après.
- Une mesure du contexte transmis aux IA.
- Une revue des documents et actifs insuffisamment couverts par REV-011.

Utiliser la délégation pour permettre des vérifications indépendantes.

Prévoir l'enregistrement d'un nouveau rapport d'audit conformément aux conventions du projet.

Ne pas présenter REV-011 comme un audit exhaustif ou une attestation de release.

## 6. Informations obligatoires pour chaque sous-tâche

Chaque constat doit être traçable individuellement dans la roadmap.

Utiliser les champs existants du projet pour enregistrer, lorsqu'ils sont disponibles :

- Identifiant du constat AUD.
- Référence vers REV-011.
- Objectif.
- Description du problème.
- Priorité initiale.
- Gravité.
- Niveau de preuve.
- Niveau de confiance.
- Difficulté estimée sur 100.
- Profil IA recommandé.
- Dépendances obligatoires.
- Relations avec les autres corrections.
- Fichiers et composants concernés.
- Solution envisagée.
- Risques associés.
- Critères d'acceptation.
- Tests nécessaires.
- Conditions de clôture.

Ne pas introduire de champs YAML non autorisés par les schémas existants.

Les informations supplémentaires doivent être placées dans les sections documentaires prévues à cet effet.

Conserver la distinction entre :

- Bug reproduit.
- Défaut établi statiquement.
- Risque conditionnel.
- Proposition d'amélioration.

Ne pas transformer les 29 constats en 29 bugs confirmés.

Conserver les priorités individuelles du rapport même lorsqu'une fonctionnalité regroupe plusieurs niveaux de priorité.

## 7. Gestion des dépendances et parallélisation

L'ordre défini représente l'ordre recommandé de réalisation et non une obligation de sérialiser toutes les opérations indépendantes.

Identifier :

- Les dépendances strictes.
- Les dépendances recommandées.
- Les tâches pouvant être réalisées simultanément.
- Les tâches modifiant les mêmes fichiers.
- Les tâches nécessitant une décision humaine.
- Les tâches nécessitant un environnement spécifique.

Permettre la parallélisation lorsque cela ne présente pas de risque de conflit ou de régression.

Ne pas créer de dépendances artificielles entre deux corrections indépendantes.

Les corrections P1 doivent être terminées avant de considérer le candidat comme prêt pour qualification.

Les corrections de sécurité nécessaires doivent être terminées avant l'activation des fonctionnalités de publication concernées.

## 8. Délégation et sélection des profils IA

Utiliser Advanced Delegation et Model Routing selon les profils réellement disponibles dans Hermes.

Utiliser les difficultés du rapport comme estimations initiales, et non comme des valeurs absolues.

Répartition indicative pour la préparation de la roadmap :

| Mission | Profil |
|---|---|
| Vérification des identifiants et références | Quick ou outil déterministe |
| Recherche des doublons | Standard |
| Structuration documentaire | Standard |
| Analyse des dépendances | Advanced |
| Vérification architecturale du plan | Advanced ou Expert |
| Contre-vérification finale | Agent indépendant adapté |

Ne pas utiliser systématiquement les modèles les plus puissants.

Ne pas déléguer des opérations déterministes pouvant être exécutées efficacement par les commandes DevBlueprint.

Ne pas relancer indéfiniment une délégation en échec.

Prévoir une solution de repli adaptée en cas de quota, timeout ou erreur du fournisseur.

## 9. Gestion des prompts et de la documentation

Respecter les conventions existantes d'archivage des prompts dans les dossiers M et F.

Archiver ce prompt au niveau approprié.

Pour les fonctionnalités qui nécessitent une référence à ce prompt, privilégier les liens vers sa source plutôt que la duplication intégrale de son contenu.

Ne pas découper automatiquement ce prompt en dizaines de fichiers.

Une opération de découpage ou de réécriture spécialisée pourra être demandée ultérieurement.

Utiliser les mécanismes existants de liens documentaires, de métadonnées, d'identifiants et d'indexation.

Ne pas recopier intégralement REV-011 dans chaque sous-tâche.

Chaque sous-tâche doit toutefois rester suffisamment explicite pour être reprise par une autre IA sans devoir charger l'ensemble du rapport.

## 10. Vérifications avant clôture

Après modification de la roadmap :

1. Vérifier que les 29 constats sont représentés.
2. Vérifier qu'aucun constat n'a été oublié ou dupliqué.
3. Vérifier les identifiants M, F et ST.
4. Vérifier les relations et dépendances.
5. Vérifier l'absence de dépendances circulaires.
6. Vérifier les métadonnées YAML.
7. Vérifier les conventions de nommage.
8. Vérifier les liens documentaires.
9. Régénérer les index nécessaires avec les commandes existantes.
10. Exécuter les validations documentaires et de roadmap appropriées.
11. Vérifier que les modifications sont limitées au périmètre autorisé.
12. Faire contrôler la cohérence du résultat par un agent indépendant si disponible.

Ne pas lancer une suite complète de tests fonctionnels sans raison si seules des modifications documentaires ont été réalisées.

Si une validation échoue, distinguer les anomalies introduites par cette mission des anomalies préexistantes identifiées dans REV-011.

## 11. Restrictions Git

L'IA réalisant cette mission ne doit jamais effectuer elle-même les commits.

Elle doit préparer et vérifier les modifications, puis transmettre les informations nécessaires à l'agent spécialisé dans la gestion des commits lorsque celui-ci est explicitement autorisé à intervenir.

Respecter le workflow Git actuel de DevBlueprint :

- Commits fonctionnels ou documentaires selon le découpage demandé.
- Commit de changelog correspondant à chaque commit concerné.
- Génération déterministe du changelog.
- Maintenance after-commit exécutée une seule fois après le lot de commits.
- Commit de maintenance uniquement si nécessaire.
- Absence de récursion infinie entre commits, changelog et maintenance.

Ne pas effectuer de push sans autorisation.

Ne pas modifier manuellement les fichiers générés si une commande dédiée existe.

## 12. Restrictions générales

Cette mission ne doit pas :

- Implémenter les 29 corrections.
- Modifier le code source pour résoudre les anomalies.
- Réaliser les refactorisations proposées.
- Introduire de nouvelles dépendances.
- Réintroduire OpenSpec.
- Modifier arbitrairement les schémas documentaires.
- Supprimer les archives historiques.
- Déclarer des corrections terminées sans preuve.
- Modifier les priorités du rapport sans justification.
- Écraser le travail existant.
- Créer une nouvelle roadmap parallèle.
- Modifier la version actuelle du produit.
- Transformer une décision produit en décision technique implicite.

## 13. Rapport final

À la fin de la mission, fournir un résumé comprenant :

- Le jalon créé ou réutilisé.
- Les fonctionnalités créées ou réutilisées.
- Les sous-tâches créées ou réutilisées.
- La correspondance complète entre AUD-001 à AUD-029 et leurs identifiants de roadmap.
- Les dépendances principales.
- Les possibilités de parallélisation.
- Les décisions humaines encore nécessaires.
- Les éventuels constats déjà corrigés depuis REV-011.
- Les fichiers modifiés.
- Les commandes de validation exécutées.
- Les résultats des validations.
- Les anomalies préexistantes.
- Les problèmes rencontrés pendant la délégation.
- La première fonctionnalité à implémenter après validation de la roadmap.

Enregistrer les éléments de traçabilité nécessaires selon les conventions documentaires existantes.

Terminer la mission après la préparation et la validation de la roadmap.

**Ne pas commencer le développement des corrections.**