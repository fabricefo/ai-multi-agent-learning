# Leçon 05 — Un premier flux LangGraph

**Objectif :** enchaîner deux étapes de veille dans un graphe explicite. Prérequis : [leçon 04 — dépendances et tests](../lesson_04_dependencies_and_tests/README.md), Python 3.11+, `langgraph` et `pytest` installés. Ici, aucun agent ni LLM : les titres sont fictifs, les fonctions déterministes, sans réseau ni clé API.

Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_05_langgraph_flow.flow
uv run pytest -q lesson_05_langgraph_flow
```

La démo imprime `À lire : Types en Python (thème : python).`.

## Lire le graphe

`EtatVeille(TypedDict)` décrit l'état partagé : `theme` est fourni à l'entrée ; `titre` et `fiche` sont ajoutés pendant l'exécution (`NotRequired` signifie qu'ils ne sont pas présents initialement). `selectionner_article` cherche un titre dans un petit catalogue local, puis `rediger_fiche` lit ce titre. Chaque nœud **renvoie une mise à jour partielle**, sans modifier directement l'état reçu.

Le trajet est `START → selectionner_article → rediger_fiche → END`. `StateGraph(EtatVeille)` assemble les nœuds et arêtes ; `compile()` prépare l'exécution ; `invoke({"theme": "python"})` rend l'état final. Le test utilise aussi `stream(..., stream_mode="updates")` pour prouver l'ordre des deux nœuds. Pour un thème inconnu, la fiche dit qu'il n'y a pas d'article : elle n'invente pas de nouvelle actualité.

## À vous de jouer

1. Avant la démo, prédisez les champs présents après chaque nœud ; comparez avec `stream(..., stream_mode="updates")` dans le test.
2. Ajoutez un titre fictif au catalogue pour `rust` et adaptez le test du thème inconnu. Que doit faire `rediger_fiche` si aucun titre n'est trouvé ?
3. Imaginez un troisième nœud qui classe la fiche : quelles arêtes faut-il changer pour le placer avant `END` ?

**Suite :** [leçon 06 — routage et contrôle qualité](../lesson_06_routing_quality/README.md). **Bonus :** [observer ce même graphe avec LangSmith](../lesson_13_langsmith_observability/README.md).

**Source officielle :** [LangGraph — Graph API (état, nœuds, arêtes, START/END)](https://docs.langchain.com/oss/python/langgraph/graph-api).
