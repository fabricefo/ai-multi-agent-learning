# Leçon 01 — Votre premier agent Pydantic AI

**Objectif :** exécuter un `Agent` qui répond à une question de veille, sans clé ni appel à un LLM. Prérequis : [leçon 00](../lesson_00_python_api/README.md), Python 3.11+, dépendances racine `pydantic-ai` et `pytest`. Durée indicative : 15 min.

Depuis la **racine du dépôt** :

```bash
uv sync
uv run python -m lesson_01_first_agent.demo
uv run pytest lesson_01_first_agent/test_demo.py
```

La réponse hors ligne est **préconfigurée** dans `REPONSE_TEST` : `TestModel` n'analyse pas réellement la question et ne produit pas une actualité. Il sert à comprendre le contrat `Agent → run_sync(question) → resultat.output` et à tester sans service externe. Les `instructions` sont envoyées à un vrai modèle, mais le modèle de test ne les interprète pas.

Dans `demo.py`, `creer_agent()` construit l'agent avec le modèle de test ; `main()` l'exécute et affiche `resultat.output`. Un agent définit notamment des instructions et un modèle ; l'exécution produit une sortie. Ne confondez pas cette démo déterministe avec une vraie recherche sur le Web : aucun outil de recherche n'est branché.

## Optionnel : véritable modèle (peut être facturé)

Le mode réel n'est **jamais** déclenché par la simple présence d'une clé. Il exige `--real`, un identifiant de modèle OpenAI choisi par vous et une clé dans l'environnement :

```bash
export TECH_WATCH_MODEL='openai:<identifiant-valide-de-votre-modèle>'
export OPENAI_API_KEY='<votre-clé>'
uv run python -m lesson_01_first_agent.demo --real
```

Ne collez pas une vraie clé dans du code, un commit, un journal ou un message. La réponse du modèle réel peut varier et n'est pas forcément vérifiée : ne l'utilisez pas comme actualité sans sources. Le mode par défaut fonctionne même si ces variables n'existent pas.

## Exercices

1. Avant de lancer la démo, prédisez la chaîne imprimée ; retrouvez où elle est définie.
2. Changez `REPONSE_TEST` puis relancez le test : pourquoi devient-il rouge ? L'attente du test est une phrase indépendante de la constante. Adaptez l'attente à la nouvelle réponse, puis rétablissez les fichiers.
3. Enlevez temporairement `custom_output_text` : observez la sortie par défaut du modèle de test. Est-ce une réponse à la question ? Rétablissez ensuite le paramètre.
4. Expliquez pourquoi `--real` est nécessaire même lorsque `OPENAI_API_KEY` est déjà défini.

**Suite :** [Leçon 02 — sortie structurée](../lesson_02_structured_output/README.md).

**Sources officielles :** [Pydantic AI — Agents](https://pydantic.dev/docs/ai/core-concepts/agent/), [Pydantic AI — modèles de test](https://ai.pydantic.dev/api/models/test/), [Pydantic AI — aperçu](https://pydantic.dev/docs/ai/overview/).
