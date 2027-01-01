# Apprendre à construire des systèmes multi-agents IA

Un parcours progressif, en français et par la pratique, autour d'un même projet fil rouge : **un assistant de veille technologique**. On commence par Python et un agent unique ; on n'ajoute plusieurs agents et un orchestrateur que lorsque leurs responsabilités deviennent distinctes.

> **État du dépôt :** parcours complet, leçons 00 à 12 et bonus 13. Les démonstrations utilisent des données fictives ; l'export LangSmith du bonus est désactivé par défaut et nécessite une action explicite.

## Parcours

- [00 — Python et API HTTP](lesson_00_python_api/README.md) : fonctions, dictionnaires, JSON, requêtes HTTP, gestion d'erreur.
- [01 — Premier agent Pydantic AI](lesson_01_first_agent/README.md) : instructions, exécution et réponse.
- [02 — Sorties structurées](lesson_02_structured_output/README.md) : modèles Pydantic et validation.
- [03 — Outils et compétence](lesson_03_tools_and_skills/README.md) : outil réellement appelé, consignes spécialisées chargées à la demande.
- [04 — Dépendances et tests](lesson_04_dependencies_and_tests/README.md) : injection de données, doubles de test et exécution hors ligne.
- [05 — Flux LangGraph minimal](lesson_05_langgraph_flow/README.md) : état, nœuds, transitions.
- [06 — Branchement et contrôle qualité](lesson_06_routing_quality/README.md) : router une information de veille.
- [07 — Agent Pydantic AI dans un graphe](lesson_07_pydantic_in_langgraph/README.md) : séparation des responsabilités.
- [08 — Deux agents spécialisés](lesson_08_two_agents/README.md) : analyse et rédaction sous contrats explicites.
- [09 — Orchestration et parallélisme](lesson_09_parallel_orchestration/README.md) : distribution, agrégation, échecs partiels.
- [10 — Checkpoints et approbation humaine](lesson_10_persistence_human/README.md) : pause et reprise en mémoire, sans publication.
- [11 — Évaluation, traces et coûts](lesson_11_evaluation/README.md) : critères mesurables, estimation fictive.
- [12 — Projet final](lesson_12_final_project/README.md) : pipeline multi-agent complet et testé.
- [13 — Bonus observabilité LangSmith](lesson_13_langsmith_observability/README.md) : tracer volontairement le graphe de la leçon 05.

Chaque leçon possède un README, un exemple Python, un test automatisé et un exercice. Lis-les dans l'ordre et modifie un exemple avant de passer au suivant. Les leçons 00 à 04 disposent aussi d'une [version HTML courte et imprimable](lessons/0000-python-api.html) ; les README restent la référence pour les détails et les exercices.

## Démarrage

Prérequis : Python 3.11–3.14 et [uv](https://docs.astral.sh/uv/).

```bash
uv sync --python 3.11
uv run pytest -q
```

Exécuter un exemple : les commandes exactes sont indiquées dans le README de chaque leçon. Les tests n'exigent **ni clé API, ni compte payant, ni accès réseau pendant leur exécution**. Quand une leçon propose un modèle distant en option, ne stocke jamais de clé dans le dépôt ; fournis-la par variable d'environnement et garde toute publication sous validation humaine.

## Comment apprendre avec ce dépôt

1. Lis l'objectif et les prérequis de la leçon.
2. Lance l'exemple et les tests ; observe le résultat réel.
3. Fais l'exercice sans regarder la solution.
4. Reviens au test pour vérifier le changement.
5. Note ce que tu confierais à un agent et ce que tu garderais déterministe.

## Conventions et limites

- **Agent** : composant pouvant prendre des décisions et invoquer des outils via un modèle.
- **Outil** : fonction Python exposée à l'agent ; son exécution reste contrôlée par le code.
- **Compétence** (*skill*) : instructions et ressources propres à une tâche. Dans la leçon 03, il s'agit d'un mécanisme pédagogique du projet, **pas** d'une prétendue API native intégrée à Pydantic AI.
- **Graphe** : orchestration explicite d'étapes et d'état ; il n'implique pas automatiquement plusieurs agents.

Les jeux de données sont fictifs. Aucune leçon n'envoie de contenu sur un blog ; seul le bonus 13 peut exporter une trace vers LangSmith si vous activez explicitement `--trace` et fournissez une clé. Les tests n'exportent aucune trace.

## Ressources

Consulte [RESOURCES.md](RESOURCES.md) pour les documentations officielles.

## Licence

[MIT](LICENSE).
