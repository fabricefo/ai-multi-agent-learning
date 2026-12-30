# Leçon 10 — Pause, reprise et approbation humaine

**Objectif :** conserver un brouillon fictif à un point d'arrêt, puis demander une validation explicite avant de poursuivre. Prérequis : [leçon 09 — orchestration parallèle](../lesson_09_parallel_orchestration/README.md), Python 3.11+, `langgraph` et `pytest`. La démo ne contacte aucun service et **ne publie jamais rien**, même après approbation.

Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_10_persistence_human.flow
uv run pytest -q lesson_10_persistence_human
```

La démo montre la prévisualisation, la pause, puis `Décision : approuve (aucune publication)`. Le `main()` fournit une réponse d'exemple pour illustrer la reprise ; il ne consulte pas une personne réelle. Dans une application, il faudrait obtenir cette réponse de l'humain, **après** lui avoir présenté le brouillon.

## Du checkpoint à la décision

`compile(checkpointer=InMemorySaver())` sauvegarde l'état en mémoire ; la configuration `{"configurable": {"thread_id": "..."}}` identifie une conversation. Après `invoke({"theme": ...}, config)`, le nœud `demander_accord` est suspendu par `interrupt({"previsualisation": ...})` ; l'appelant voit le brouillon et `__interrupt__`, **sans décision**. La reprise utilise le **même graphe compilé et le même `thread_id`** avec `Command(resume={"approved": True})`. Un autre thread conserve son propre état et sa propre pause.

Le nœud interrompu est **réexécuté depuis son début** à la reprise : il reste sans effet de bord, notamment sans envoi ni publication avant `interrupt`. Seul un dictionnaire exactement égal à `{"approved": True}` (valeur booléenne réelle, aucune autre clé) donne `approuve` ; `False`, une clé absente, un champ supplémentaire ou une valeur mal typée donnent `refuse`. En LangGraph 1.3.6, `Command(resume={})` est interprété comme une map vide d'identifiants d'interrupt et `Command(resume=None)` ne livre pas une réponse ; la fonction `reprendre(graphe, config, reponse)` convertit ces deux valeurs manquantes en refus explicite avant `Command(resume=...)`. Utilisez cette fonction à la frontière des réponses humaines ; ne passez pas ces deux valeurs directement à `invoke`.

`InMemorySaver` sert à apprendre et tester : ses checkpoints disparaissent à l'arrêt du processus, **ce n'est pas une persistance durable**. Une reprise réelle entre processus demanderait un stockage persistant. L'approbation ici ne déclenche aucun effet externe : le graphe s'arrête sur une décision et une prévisualisation.

## À vous de jouer

1. Lancez deux threads sur la même instance et refusez seulement le premier ; inspectez `get_state(config)` du second.
2. Essayez `{"approved": 1}`, `{"approved": "true"}` et `{}` via `reprendre` ; pourquoi aucun ne vaut-il une approbation ?
3. Repérez la fonction rejouée lors de la reprise : quel problème introduirait un envoi de courrier avant l'appel à `interrupt` ?

**Précédent :** [leçon 09 — orchestration parallèle](../lesson_09_parallel_orchestration/README.md). **Suite :** [leçon 11 — évaluation](../lesson_11_evaluation/README.md).

**Sources officielles :** [LangGraph — interrupts et reprise](https://docs.langchain.com/oss/python/langgraph/interrupts), [LangGraph — persistence, checkpoints et threads](https://docs.langchain.com/oss/python/langgraph/persistence).
