# Apprendre à construire des systèmes multi-agents IA

Un parcours progressif, en français et par la pratique, autour d'un même projet fil rouge : **un assistant de veille technologique**. On commence par Python et un agent unique ; on n'ajoute plusieurs agents et un orchestrateur que lorsque leurs responsabilités deviennent distinctes.

> **État du dépôt :** premier lot réalisé : leçons 00 à 04. Les leçons 05 à 12 sont une feuille de route, pas encore des implémentations.

## Parcours

- [00 — Python et API HTTP](lesson_00_python_api/README.md) : fonctions, dictionnaires, JSON, requêtes HTTP, gestion d'erreur.
- [01 — Premier agent Pydantic AI](lesson_01_first_agent/README.md) : instructions, exécution et réponse.
- [02 — Sorties structurées](lesson_02_structured_output/README.md) : modèles Pydantic et validation.
- [03 — Outils et compétence](lesson_03_tools_and_skills/README.md) : outil réellement appelé, consignes spécialisées chargées à la demande.
- [04 — Dépendances et tests](lesson_04_dependencies_and_tests/README.md) : injection de données, doubles de test et exécution hors ligne.
- 05 — Flux LangGraph minimal : état, nœuds, transitions.
- 06 — Branchement et contrôle qualité : router une information de veille.
- 07 — Agent Pydantic AI dans un nœud LangGraph : séparation des responsabilités.
- 08 — Deux agents spécialisés : analyse et rédaction sous contrats explicites.
- 09 — Orchestration et parallélisme : distribution, agrégation, échecs partiels.
- 10 — État persistant, reprise et approbation humaine avant toute action externe.
- 11 — Évaluation, traces et coûts : critères mesurables.
- 12 — Projet final : pipeline multi-agent complet et testé.

Chaque leçon implémentée possède un README, un exemple Python, un test automatisé et un exercice. Lis-les dans l'ordre et modifie un exemple avant de passer au suivant. Une [version HTML courte et imprimable](lessons/0000-python-api.html) accompagne chaque leçon ; les README restent la référence pour les détails et les exercices.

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

Les jeux de données sont fictifs. Aucune leçon n'envoie de contenu sur un blog ou un service tiers.

## Ressources

Consulte [RESOURCES.md](RESOURCES.md) pour les documentations officielles. [MISSION.md](MISSION.md) précise l'objectif pédagogique et [NOTES.md](NOTES.md) les choix de conception.
