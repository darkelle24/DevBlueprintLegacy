---
schema_version: 1
id: REV-002
type: review
title: Validation du dépôt DevBlueprint auto-hébergé
status: implemented
summary: Vérifications du bootstrap, du périmètre distribué et de l'auto-mise à jour.
tags: []
relations:
  - type: validates
    target: DEC-002
evidence:
  - code/tests/integration/test_self_hosting.py
  - code/tests/integration/test_updates.py
  - code/development/check_wheel.py
  - .github/workflows/ci.yml
---

# Validation du dépôt DevBlueprint auto-hébergé

## Périmètre

Lors de cet essai, le dépôt principal utilisait le socle 0.1.0, généré à partir de la roue
validée. Il utilise les mêmes réponses Copier, verrou, manifeste, contrats et
mécanisme de configuration des modules que les dépôts générés. Le code source
et le template candidat 0.1.1 sont versionnables indépendamment de la racine
installée. Les fichiers Python, les tests et les outils internes sont sous
`code/`.

## Scénarios vérifiés

- La CLI stable et la candidate valident les contrats du dépôt principal.
  Le dépôt configure et exécute lui-même Markdownlint.
- Une copie jetable du dépôt sert à la fois de source Git et de projet mis
  à jour. Un enfant est généré et validé avant application. Le plan refuse un
  arbre sale, et le plan accepté préserve tous les octets de `code/`. Le
  commit Git de sauvegarde reste accessible après l'application.
- La génération depuis le candidat transmet uniquement l'amorce de `code/`.
  L'ajout intentionnel d'un fichier sous `code/template/code/template/`
  est refusé par la politique de distribution.
- Un checkout contenant un socle corrompu et dépourvu de ses schémas permet
  de construire la roue et le sdist et de générer un enfant avec la CLI
  reconstruite. Les tests vérifient le chemin du template dans la roue.
- Un projet créé depuis un ancien commit qui déclare `template/` peut
  évoluer vers un commit déclarant `code/template/`.

## Résultats et artefacts

- Windows x64, Python 3.12.16. Les 42 tests ont réussi depuis la roue avec
  les intégrations npm et Docker réelles activées.
- Linux en conteneur, Python 3.11.2. Les 41 tests sélectionnés ont réussi,
  dont l'installation npm réelle. Le test Docker a été exclu de cette suite.
- L'image locale `devblueprint:0.1.1` a été construite et testée. La CLI
  dans le conteneur en lecture seule a produit un plan de génération 0.1.1.
- OpenSpec 2.2.0 a validé la spécification `self-hosting` en mode strict.
  Actionlint a validé les workflows de CI et de publication. Markdownlint
  a validé les 16 documents sélectionnés par la configuration du projet.

| Fichier | SHA-256 |
| --- | --- |
| `devblueprint-0.1.1-py3-none-any.whl` | `30f7ffb1fe140c616fe36d243cdd453ecab5ba4b689248bbf69b4e688d031174` |
| `devblueprint-0.1.1.tar.gz` | `ff8fb237a3fcc7022efeac276ebe1c67a5b7cb1fbea2076b39aad44ce30fa82a` |

## Reproduction

```shell
python -m pip install ".[test]"
blueprint validate
python -m pytest code/tests/integration/test_self_hosting.py
python -m pytest code/tests/integration/test_updates.py
python -m build
python code/development/check_wheel.py
blueprint docker build --target ci
blueprint docker test --target ci
```

Le test de reconstruction utilise le backend de build présent dans
`.[test]`. Les essais npm et Docker réels s'activent avec
`DEVBLUEPRINT_TEST_NETWORK=1` et `DEVBLUEPRINT_TEST_DOCKER=1`.

La mise à jour 0.1.1 a été appliquée dans une copie jetable. L'exécution des
workflows sur GitHub Actions reste à vérifier.

<!-- blueprint:relations:start -->
<!-- blueprint:generated sha256=9483de42ded28642d9167709e5a607c32164b1854c3cd6134c29178be672f002 -->

## Relations documentaires

| Relation | Document |
| --- | --- |
| Valide | [self-hosting — decisions](../decisions/self-hosting.md) |

<!-- blueprint:relations:end -->
