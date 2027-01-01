# Leçon 13 — Bonus : comprendre l’observabilité avec LangSmith

**Ce que vous allez apprendre :** voir *comment* un graphe LangGraph arrive à son résultat, et pas seulement lire le résultat final. Nous reprenons le petit graphe de la [leçon 05](../lesson_05_langgraph_flow/README.md). Pas besoin de connaître LangSmith avant de commencer.

## Le problème : une bonne réponse ne raconte pas toute l’histoire

Notre assistant de veille reçoit le thème `python`. Il effectue deux étapes :

```text
Thème « python » → sélectionner un article → rédiger une fiche → résultat final
```

À l’écran, on ne voit que :

```text
À lire : Types en Python (thème : python).
```

Mais si le résultat était mauvais, **quelle étape faudrait-il corriger ?** Le choix de l’article ou la rédaction de la fiche ? La sortie seule ne permet pas de le savoir.

Une **trace d’exécution** aide à répondre : elle montre les étapes parcourues, les données reçues et produites par chacune, ainsi que des informations comme leur durée ou les erreurs éventuelles. **LangGraph** organise l’exécution du graphe ; **LangSmith** est un service qui peut recueillir et afficher ses traces. Tracer ne rend pas le graphe meilleur automatiquement : cela aide à comprendre ce qui s’est passé. [Documentation officielle sur l’observabilité](https://docs.langchain.com/oss/python/langchain/observability).

## Essayez d’abord sans compte LangSmith

Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_13_langsmith_observability.observability
```

Vous devez voir la fiche finale ci-dessus. Il n’y a **ni clé API ni export distant** pour cette première exécution. Le code désactive explicitement le traçage de cette invocation, même si `LANGSMITH_TRACING=true` est déjà défini dans votre environnement. Cette protection ne concerne pas les autres appels éventuels de votre application.

Pour lancer les tests de cette leçon, toujours depuis la racine :

```bash
uv run pytest -q lesson_13_langsmith_observability
```

## Regardez le code, étape par étape

Ouvrez [`observability.py`](observability.py). Trois éléments comptent :

1. `construire_graphe().invoke({"theme": "python"}, ...)` exécute **le même graphe que dans la leçon 05**. On ne change pas sa logique pour l’observer.
2. `tracing_context(enabled=exporter)` entoure cette exécution. Par défaut, `exporter=False` : pas de trace envoyée par cet exemple. Avec `--trace`, `exporter=True` : l’export est demandé explicitement.
3. `run_name`, `tags` et `metadata` donnent un nom et des repères à l’exécution. Ici `veille-fictive`, `demo-fictive` et `scenario=veille-python` servent à reconnaître cette démonstration ; ils ne changent pas la fiche produite.

Le programme vérifie la présence de `LANGSMITH_API_KEY` **avant** de lancer le graphe si vous demandez `--trace`. Les tests vérifient ce garde-fou et simulent l’activation du traçage **sans envoyer de données sur le réseau**. [Documentation officielle sur le traçage conditionnel](https://docs.langchain.com/langsmith/conditional-tracing).

## Option : voir une trace dans LangSmith

**Cette partie est facultative.** Créez d’abord votre compte et configurez la destination de traçage selon la [documentation LangSmith](https://docs.langchain.com/oss/python/langchain/observability). Suivant votre configuration, un agent et un environnement enregistrés peuvent aussi être nécessaires. Fournissez ensuite `LANGSMITH_API_KEY` à votre processus par une variable d’environnement — **jamais dans le code ou dans Git** — puis, depuis la racine du dépôt :

```bash
uv run python -m lesson_13_langsmith_observability.observability --trace
```

Cette fois, les **entrées et sorties du graphe**, ainsi que ses étapes, peuvent quitter votre machine vers LangSmith. L’exemple utilise des données fictives ; n’y substituez pas de données personnelles ou confidentielles. La commande avec `--trace` n’a pas été exécutée pour valider cette leçon : sa réussite et l’apparition d’une trace distante dépendront de votre configuration.

## À vous de jouer

- Avant d’ouvrir le code de la leçon 05, nommez les deux étapes que vous aimeriez voir dans une trace. Quelle erreur chacune pourrait-elle provoquer ?
- Changez le `scenario` fictif en `veille-agents`, puis adaptez et relancez le test. En quoi ce repère aiderait-il à retrouver une exécution parmi plusieurs ?
- Imaginez que la fiche contienne le nom d’un client : autoriseriez-vous l’export tel quel ? Qu’enlèveriez-vous avant de tracer ?

Si une étape vous bloque, envoyez-moi votre commande et ce que vous voyez : on la déboguera ensemble. Pour revoir les termes, consultez le [glossaire](../reference/glossary.md) ; pour comparer avec une trace purement locale, voyez la [leçon 11](../lesson_11_evaluation/README.md).
