# Leçon 13 — Bonus : observabilité LangGraph avec LangSmith

**Objectif :** distinguer la sortie d'un graphe de sa trace d'exécution. Prérequis : [leçon 05 — flux LangGraph](../lesson_05_langgraph_flow/README.md). Nous réutilisons son graphe déterministe à deux nœuds, sans modèle ni données réelles.

Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_13_langsmith_observability.observability
uv run pytest -q lesson_13_langsmith_observability
```

La démo imprime `À lire : Types en Python (thème : python).`. **Sans `--trace`, aucune trace n'est exportée vers LangSmith par cet exemple**, même si `LANGSMITH_TRACING=true` est défini globalement : `tracing_context(enabled=False)` encadre l'invocation. Cette portée ne garantit rien concernant les autres appels de votre application.

## Ce que l'on observe

La **sortie** est la fiche finale ; une **trace** décrit l'exécution (étapes, entrées/sorties, durée et erreurs éventuelles). Les `tags` et `metadata` identifient ce scénario fictif ; le `run_name` nomme l'invocation. La [leçon 11](../lesson_11_evaluation/README.md) introduit une trace *locale* pédagogique : elle ne remplace pas un service d'observabilité.

**Option volontaire — export distant :** après création de votre espace LangSmith et configuration du traçage adaptée à votre compte, fournissez `LANGSMITH_API_KEY` dans l'environnement du processus (jamais dans le code ou Git), puis lancez `uv run python -m lesson_13_langsmith_observability.observability --trace`. Les données de l'invocation (y compris les entrées/sorties du graphe) peuvent alors quitter la machine vers LangSmith. Ici les données sont fictives ; ne testez pas avec des données personnelles. Cette commande distante est **documentée, mais pas exécutée dans les tests** : ceux-ci simulent l'activation sans réseau. Si votre configuration LangSmith exige un agent enregistré, renseignez aussi les variables indiquées dans la documentation officielle.

## À vous de jouer

1. Avant de lire le code, devinez ce que voit un utilisateur avec la sortie seule et ce qu'une trace pourrait révéler sur les deux nœuds.
2. Changez le `scenario` fictif en `veille-agents`, puis adaptez et relancez le test. Pourquoi une métadonnée stable est-elle utile pour filtrer les traces ?
3. Dans un projet réel, quelles données faudrait-il masquer ou exclure avant d'activer l'export ? Demandez-moi de relire votre réponse.

**Référence :** [glossaire](../reference/glossary.md). **Sources officielles :** [LangChain — observabilité LangSmith](https://docs.langchain.com/oss/python/langchain/observability) et [LangSmith — traçage conditionnel](https://docs.langchain.com/langsmith/conditional-tracing).
