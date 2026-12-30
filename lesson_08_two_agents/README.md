# Leçon 08 — Deux agents spécialisés, un transfert typé

[← Leçon 07 : agent dans le graphe](../lesson_07_pydantic_in_langgraph/README.md) · [Leçon 09 : orchestration parallèle →](../lesson_09_parallel_orchestration/README.md)

## Concept

Deux instances **distinctes** de `Agent` sont appelées par deux nœuds LangGraph : `analyste` reçoit uniquement l'`Article` fictif et produit une `Analyse` validée (sujet, source, constat, pertinence) ; `redacteur` reçoit **uniquement** cette `Analyse` sérialisée et produit un `Brouillon` validé (titre, texte). Il ne lit pas directement l'article brut. Le routage déterministe écarte les analyses non pertinentes, sans appeler le rédacteur. Aucun nœud de publication : même un brouillon produit reste `à valider` par une personne. La validation du format ne vérifie pas la véracité des informations.

La démo utilise deux `FunctionModel` distincts, déterministes et hors ligne. Ils consomment chacun le prompt de leur rôle et proposent une sortie structurée à leur agent ; ils simulent la mécanique sans prétendre reproduire les décisions d'un modèle distant. Les tests injectent des modèles espions pour vérifier les deux invocations, l'ordre, les données réellement transférées et la branche écartée. Aucun réseau ni clé API.

## Exécution

Depuis la racine du dépôt, avec Python 3.11+ :

```bash
uv sync --group dev
uv run python -m lesson_08_two_agents.flow
uv run pytest -q lesson_08_two_agents
```

La sortie comprend une analyse, un brouillon et `statut: "brouillon à valider"` ; elle n'envoie rien à un service externe.

## À vous de jouer

1. Modifiez le contenu fictif pour qu'il ne mentionne pas les graphes : vérifiez que le rédacteur n'est pas appelé et que le statut devient `écarté`.
2. Ajoutez un champ `angle` à `Analyse` ; faites-le utiliser par le rédacteur et vérifiez précisément le prompt de transfert.
3. Quel champ de l'article brut ne devrait jamais être transmis au rédacteur ? Écrivez un test qui le prouve.

**Documentation officielle :** [Pydantic AI — agents](https://pydantic.dev/docs/ai/agents/overview/), [Pydantic AI — sorties structurées](https://pydantic.dev/docs/ai/core-concepts/output/), [Pydantic AI — FunctionModel](https://pydantic.dev/docs/ai/guides/testing/), [LangGraph — Graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api).
