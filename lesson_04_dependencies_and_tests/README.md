# Leçon 04 — Injection de dépendances et tests hors ligne

**Fil rouge :** pour rendre l'assistant de veille testable, le dépôt d'articles devient une dépendance injectée à chaque exécution, au lieu d'une connexion cachée dans l'outil. `DepotArticles` décrit le contrat ; `DependancesVeille` regroupe les services ; `agent = Agent("test", deps_type=DependancesVeille, ...)` déclare le type attendu. `@agent.tool` donne accès à `ctx: RunContext[DependancesVeille]` ; `ctx.deps.depot` fournit le dépôt de **ce run**. `DepotLocal` est un exemple en mémoire ; en production, une autre implémentation pourrait satisfaire le même contrat.

`FauxDepot` mémorise les appels et renvoie un titre contrôlé. Les tests vérifient l'argument passé au dépôt, le retour de l'outil et la réponse de l'agent : ils ne testent pas seulement une fonction appelée directement. `FunctionModel` impose un appel précis à `lire_articles(theme="python")` et restitue le retour ; `TestModel` génère lui-même un argument depuis le schéma (ici `"a"`), utile pour vérifier le câblage, **pas** la pertinence métier du modèle. `agent.override(deps=..., model=...)` illustre le remplacement provisoire pendant un test. Le modèle de base `"test"` est hors ligne ; `models.ALLOW_MODEL_REQUESTS = False` interdit les modèles non-test dans les tests et la démo. Aucun service distant, aucune clé API.

## Prérequis et exécution

Python 3.11+, dépendances racine `pydantic-ai` et `pytest`. Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python lesson_04_dependencies_and_tests/veille.py
uv run python -m pytest -q lesson_04_dependencies_and_tests
```

Ou avec les dépendances installées dans un environnement virtuel :

```bash
python lesson_04_dependencies_and_tests/veille.py
python -m pytest -q lesson_04_dependencies_and_tests
```

Sortie attendue de la démo : `Types en Python; Tester un agent`. Lire `veille.py`, puis `test_veille.py` ; distinguer la classe `DepotLocal` du faux employé en test.

## À vous de jouer

1. Étendez `FauxDepot` pour renvoyer une liste vide et vérifiez la réponse `Aucun article.`.
2. Ajoutez un thème `rust` au dépôt local et testez l'appel exact avec un `FunctionModel` dédié. Pourquoi `TestModel` seul ne suffit-il pas pour choisir ce thème ?
3. Imaginez un dépôt HTTP : quelles parties du code de l'agent peuvent rester inchangées si ce dépôt respecte `DepotArticles` ? Gardez les tests hors ligne.

**Sources officielles :** [Dependencies / RunContext / override](https://pydantic.dev/docs/ai/core-concepts/dependencies/), [Testing avec TestModel et FunctionModel](https://pydantic.dev/docs/ai/guides/testing/), [Function Tools](https://pydantic.dev/docs/ai/tools-toolsets/tools/).
