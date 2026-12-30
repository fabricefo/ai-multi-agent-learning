# Leçons 05–12 et licence MIT — Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Achever le parcours de veille multi-agent, du graphe simple à un projet final, et publier sous MIT.

**Architecture:** Huit dossiers de leçons importables, chacun indépendant et incrémental par concept autour d'une veille fictive, avec README, démo et tests hors ligne. Le projet final réassemble des composants et rend visible la validation humaine avant tout effet externe ; publication interdite dans la démonstration.

**Tech Stack:** Python 3.11+, Pydantic AI 1.x, LangGraph 1.x, pytest, uv.

---

### Task 1: Environnement et droit de réutilisation
**Files:** `LICENSE`, `pyproject.toml`, `uv.lock`, `README.md`.
**Steps:** ajouter le texte MIT explicitement autorisé ; installer LangGraph ; vérifier imports et tests existants ; documenter licence.

### Task 2: Leçons 05 et 06 — graphe et routage
**Files:** `lesson_05_langgraph_flow/{README.md,flow.py,test_flow.py,__init__.py}`, `lesson_06_routing_quality/{README.md,flow.py,test_flow.py,__init__.py}`.
**Test:** `uv run pytest -q lesson_05_langgraph_flow lesson_06_routing_quality`.
**Contract:** état TypedDict, nœuds déterministes, START/END, routage conditionnel, deux chemins testés et exemple sans API.

### Task 3: Leçons 07 et 08 — intégration et spécialisation
**Files:** `lesson_07_pydantic_in_langgraph/{README.md,flow.py,test_flow.py,__init__.py}`, `lesson_08_two_agents/{README.md,flow.py,test_flow.py,__init__.py}`.
**Test:** `uv run pytest -q lesson_07_pydantic_in_langgraph lesson_08_two_agents`.
**Contract:** un agent Pydantic AI dans un nœud ; puis deux agents aux rôles et contrats distincts, déterministes et réellement invoqués.

### Task 4: Leçons 09 et 10 — parallélisme et reprise
**Files:** `lesson_09_parallel_orchestration/{README.md,flow.py,test_flow.py,__init__.py}`, `lesson_10_persistence_human/{README.md,flow.py,test_flow.py,__init__.py}`.
**Test:** `uv run pytest -q lesson_09_parallel_orchestration lesson_10_persistence_human`.
**Contract:** Send + reducer pour plusieurs thèmes et échec partiel explicite ; checkpointer, thread_id, interrupt/Command(resume=...), refus par défaut, aucun effet externe automatique. Noter que l'InMemorySaver n'est pas durable après arrêt du processus.

### Task 5: Leçon 11 — évaluation
**Files:** `lesson_11_evaluation/{README.md,evaluate.py,test_evaluate.py,__init__.py}`.
**Test:** `uv run pytest -q lesson_11_evaluation`.
**Contract:** jeu de cas fictifs, métriques déterministes, traces locales sans données sensibles, coût estimé explicitement non facturé.

### Task 6: Leçon 12 — synthèse
**Files:** `lesson_12_final_project/{README.md,project.py,test_project.py,__init__.py}`.
**Test:** `uv run pytest -q lesson_12_final_project`.
**Contract:** au moins deux rôles d'agents Pydantic réellement appelés dans un graphe ; outils et validation de sortie ; orchestrateur multi-sujets ; contrôle qualité ; checkpoint + approbation explicite. Aucun réseau ni publication ; scénario complet et tests refus/acceptation/échec partiel.

### Task 7: Documentation et livraison
**Files:** `README.md`, `MISSION.md`, `NOTES.md`, `RESOURCES.md`, `reference/glossary.md`, `LICENSE`, éventuellement fiches HTML correspondant aux nouvelles leçons.
**Steps:** signaler 00–12 comme livrées seulement après tests ; découper future série de trois articles en arcs 00–04, 05–08, 09–12, sans rédiger/publier les articles maintenant ; vérifier tous liens et commandes README, secrets, tests et démos ; revue d'intégration indépendante ; commit/push et lecture distante du dépôt.

**Acceptance:** `uv run pytest -q` vert ; 13 démos exécutées sans clé ; liens locaux valides ; absence de secrets et d'effets externes ; 8 nouveaux README ; licence MIT sur GitHub.
