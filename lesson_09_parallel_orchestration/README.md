# Leçon 09 — Orchestrer plusieurs thèmes en parallèle

**Objectif :** distribuer une veille fictive à plusieurs workers LangGraph et réunir leurs réponses. Prérequis : [leçon 08 — deux agents](../lesson_08_two_agents/README.md), Python 3.11+, `langgraph` et `pytest`. Cette leçon remplace les appels aux modèles par des données locales déterministes : ni réseau, ni clé API.

Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_09_parallel_orchestration.flow
uv run pytest -q lesson_09_parallel_orchestration
```

La démo imprime trois lignes ordonnées : `python` réussi, `rust` en échec, puis `agents` réussi.

## Distribuer, réduire, agréger

`distribuer` envoie un `Send("traiter_theme", {"index": i, "theme": theme})` pour **chaque** entrée. Le worker reçoit donc sa propre entrée, et non la liste entière. Ses réponses alimentent `resultats: Annotated[list[Result], operator.add]` : le réducteur concatène les listes issues des branches concurrentes, sans supposer leur ordre d'arrivée. `agreger` trie selon `index`, puis vérifie que les index couvrent exactement chaque position initiale et que les thèmes correspondent. Une entrée répétée reste une entrée distincte grâce à son index.

`rust` n'a volontairement pas de fiche : le worker renvoie un enregistrement `{"statut": "echec", ...}`. C'est un **échec métier simulé et capturé**, qui permet de montrer une synthèse partielle avec autant de résultats que d'entrées. Une exception non interceptée d'un worker est différente : elle fait échouer l'exécution du graphe ; le réducteur ne transforme pas automatiquement cette exception en résultat partiel. En production, il faudrait définir explicitement la politique de capture, d'échec et de reprise. Cet exemple attend au moins un thème pour atteindre le nœud d'agrégation.

## À vous de jouer

1. Inversez l'ordre des trois thèmes et vérifiez que la sortie suit les **index d'entrée**, pas l'ordre alphabétique.
2. Ajoutez deux occurrences de `python` et vérifiez que chacun reçoit son propre résultat.
3. Ajoutez un thème fictif au catalogue ; que se passerait-il si un worker levait une vraie exception au lieu de renvoyer `statut: echec` ?

**Précédent :** [leçon 08 — deux agents](../lesson_08_two_agents/README.md). **Suite :** [leçon 10 — persistance et validation humaine](../lesson_10_persistence_human/README.md).

**Sources officielles :** [LangGraph — Graph API (Send et réducteurs)](https://docs.langchain.com/oss/python/langgraph/graph-api), [LangGraph — workflows et agents (orchestration)](https://docs.langchain.com/oss/python/langgraph/workflows-agents).
