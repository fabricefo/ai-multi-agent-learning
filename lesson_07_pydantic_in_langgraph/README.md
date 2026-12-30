# Leçon 07 — Un agent Pydantic AI dans LangGraph

[← Leçon 06 : routage qualité](../lesson_06_routing_quality/README.md) · [Leçon 08 : deux spécialistes →](../lesson_08_two_agents/README.md)

## Concept

Le graphe décide **quand** agir : `START → agent_fiche → relecture → END`. Le nœud `agent_fiche` appelle réellement `agent.run_sync(...)` ; Pydantic AI impose `output_type=Fiche` et valide la réponse du modèle avant de la placer dans l'état. Le nœud suivant marque seulement `à relire` : il ne publie pas. L'article et sa source sont fictifs, non vérifiés.

La démo utilise un `FunctionModel` déterministe qui lit l'article et propose les arguments de sortie structurée ; ce n'est pas une intelligence artificielle réelle ni une garantie de qualité éditoriale. Les tests injectent un autre `FunctionModel` pour prouver que l'agent est exécuté **dans** le nœud et qu'une priorité invalide est refusée. Aucun réseau ni clé API ; la démo interdit les requêtes vers un vrai modèle.

## Exécution

Depuis la racine du dépôt, avec Python 3.11+ :

```bash
uv sync --group dev
uv run python -m lesson_07_pydantic_in_langgraph.flow
uv run pytest -q lesson_07_pydantic_in_langgraph
```

La sortie comprend une fiche validée (priorité 2) et `statut: "à relire"`.

## À vous de jouer

1. Ajoutez un champ `theme` à `Article` et `Fiche` ; transmettez-le par le nœud agent et vérifiez-le en test.
2. Remplacez le modèle de test par un `FunctionModel` qui propose une priorité 6 ; observez l'échec après les tentatives de validation.
3. Pourquoi un `BaseModel` appelé **après** `graph.invoke` ne prouverait-il pas que l'agent a été exécuté dans le graphe ?

**Documentation officielle :** [Pydantic AI — sorties structurées](https://pydantic.dev/docs/ai/core-concepts/output/), [Pydantic AI — tests et FunctionModel](https://pydantic.dev/docs/ai/guides/testing/), [LangGraph — Graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api).
