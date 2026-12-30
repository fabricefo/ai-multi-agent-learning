# Leçon 03 — Outils et « skills » locaux

**Fil rouge :** un assistant de veille tech charge une consigne métier, puis cherche dans un catalogue d'articles local. Un outil Pydantic AI est une fonction Python exposée au modèle : `@agent.tool_plain` s'emploie sans contexte ; `@agent.tool` (leçon 04) reçoit `RunContext`. La signature et la docstring décrivent l'outil au modèle. L'appel et la réponse de l'outil figurent dans les messages d'exécution.

Ici, un **skill** désigne seulement une fiche Markdown **appartenant au projet**, lue à la demande par `charger_skill`. Ce n'est **pas** une API native de skills Pydantic AI. Le nom est validé par liste blanche : le modèle ne peut pas lire un chemin arbitraire. Le petit `FunctionModel` de démonstration remplace la décision du LLM pour rendre le parcours reproductible : il charge la fiche, lit son mot-clé dans le *retour de l'outil*, puis appelle `chercher_articles` avec ce mot-clé. Les deux fonctions sont réellement enregistrées par les décorateurs et exécutées par l'agent ; aucune API externe n'est appelée.

## Prérequis et exécution

Python 3.11+, dépendances racine `pydantic-ai` et `pytest`. Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python lesson_03_tools_and_skills/veille.py
uv run python -m pytest -q lesson_03_tools_and_skills
```

Sans `uv`, dans un environnement virtuel où les dépendances sont installées :

```bash
python lesson_03_tools_and_skills/veille.py
python -m pytest -q lesson_03_tools_and_skills
```

Sortie attendue de la démo : `py-101 — Valider des données avec Pydantic`. Regardez `skills/veille_python.md`, `veille.py`, puis `test_veille.py`. Le test remplace temporairement la fiche par un mot-clé `rust` et vérifie que **le vrai chargement de la fiche**, **la vraie recherche enregistrée** et la réponse de l'agent changent ensemble. `models.ALLOW_MODEL_REQUESTS = False` bloque tout modèle non-test dans les tests.

## À vous de jouer

1. Ajoutez une fiche `veille_rust.md` à la liste blanche, choisissez son mot-clé et étendez le scénario et les tests pour cette fiche.
2. Ajoutez un article au catalogue. Testez une recherche insensible à la casse et une recherche sans résultat.
3. Pourquoi un chemin de fichier passé tel quel par le modèle à `charger_skill` serait-il dangereux ?

**Sources officielles :** [Function Tools](https://pydantic.dev/docs/ai/tools-toolsets/tools/), [Unit testing — TestModel et FunctionModel](https://pydantic.dev/docs/ai/guides/testing/).
