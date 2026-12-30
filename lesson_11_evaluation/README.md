# Leçon 11 — Évaluation, traces et coût estimé

**Fil rouge :** avant de déclarer une veille tech « bonne », on la compare à une vérité de référence. `evaluate.py` contient trois cas fictifs (articles Python, Rust et sécurité) avec des identifiants et des labels `pertinent` / `non_pertinent`. Aucune requête, clé API ou donnée réelle n'est nécessaire : les prédictions sont fixées à l'avance pour isoler le calcul des métriques du comportement d'un LLM.

## Prérequis et exécution

Python 3.11+, `uv` et `pytest` (dépendances de développement du dépôt). Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_11_evaluation.evaluate
uv run pytest -q lesson_11_evaluation
```

La démo et les tests fonctionnent hors ligne une fois les dépendances installées. Lisez `evaluate.py`, puis `test_evaluate.py`. Navigation : [sommaire du parcours](../README.md) · [leçon 04 — tests hors ligne](../lesson_04_dependencies_and_tests/README.md). La leçon 10 précède celle-ci dans le parcours prévu ; la leçon 12 la prolonge avec le projet final.

## Mesurer sans masquer les cas limites

Pour chaque cas, **précision = VP / (VP + FP)** et **rappel = VP / (VP + FN)**. Les dénominateurs et les comptes de vrais positifs (VP), faux positifs (FP) et faux négatifs (FN) figurent dans `Rapport` et dans l'affichage. Une prédiction inconnue de la vérité de référence est un FP ; un article pertinent non sélectionné est un FN. Les doublons et les labels autres que les deux valeurs admises sont rejetés. Si un dénominateur vaut zéro, la métrique correspondante vaut **0,0 par convention pédagogique**, et non un score de qualité parfait. La démo montre notamment un cas sans prédiction.

`TraceLocale` conserve seulement les noms d'étapes (`validation`, `comparaison`) et leurs compteurs. Elle ne contient ni texte source, ni titre, ni identifiant des articles ; aucun export ni service de télémétrie n'est activé. Dans un système réel, une trace permet de retrouver les appels, durées et erreurs, mais il faut définir une politique de confidentialité avant d'enregistrer prompts, réponses et arguments d'outils.

`estimer_cout_usd` utilise `Decimal` et **des tarifs inventés pour cet exercice** : 1,00 USD / million de jetons d'entrée et 4,00 USD / million de jetons de sortie, arrondis au micro-dollar. Les quantités de la démo (1 250 / 500 jetons) sont illustratives, **pas des consommations mesurées ni une facture fournisseur**. Les tarifs réels varient selon le modèle, le fournisseur et la date.

## À vous de jouer

1. Ajoutez un cas fictif avec une prédiction inconnue et calculez VP, FP, FN, précision et rappel à la main avant de lancer les tests.
2. Testez le cas sans article pertinent : pourquoi le rappel défini à zéro n'est-il pas une preuve d'échec du système ?
3. Imaginez une instrumentation de production : quelles données faut-il exclure des traces, et comment comparer une estimation à une facture réelle sans les confondre ?

**Sources officielles pour aller plus loin :** [Pydantic Evals — concepts (Dataset, Case, Evaluator)](https://pydantic.dev/docs/ai/evals/getting-started/core-concepts/), [Pydantic AI — instrumentation et confidentialité](https://pydantic.dev/docs/ai/capabilities/instrumentation/). Ces outils ne sont pas requis par la démo : ici, l'évaluation et les traces restent de simples objets Python locaux.
