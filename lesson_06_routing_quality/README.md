# Leçon 06 — Routage et contrôle qualité

**Objectif :** décider quel chemin suit un article avant de valider le résultat. Prérequis : [leçon 05 — premier flux LangGraph](../lesson_05_langgraph_flow/README.md), Python 3.11+, `langgraph` et `pytest`. Les deux titres sont fictifs ; cette démo n'utilise ni LLM, ni réseau, ni clé API.

Depuis la **racine du dépôt** :

```bash
uv sync --group dev
uv run python -m lesson_06_routing_quality.flow
uv run pytest -q lesson_06_routing_quality
```

La démo imprime une ligne `retenu (qualité : True)` pour « Types en Python » et une ligne `écarté (qualité : True)` pour « Rust pour débutants ».

## Deux chemins, un contrôle commun

L'état `EtatVeille(TypedDict)` reçoit `theme` et `titre`. `evaluer_pertinence` détermine si le thème figure comme **mot entier** dans le titre (comparaison insensible à la casse ; critère volontairement simpliste, pas une analyse sémantique). `choisir_chemin` est une fonction de routage : `add_conditional_edges` dirige vers `rediger_fiche` si l'article est pertinent, sinon vers `ignorer_article`. Les branches se rejoignent dans `controler_qualite`, puis `END` :

```text
START → evaluer_pertinence ── pertinent ──→ rediger_fiche ──┐
                          └─ hors sujet ──→ ignorer_article ─┤
                                            controler_qualite → END
```

Le contrôle est un **vrai nœud exécuté sur les deux chemins** : il vérifie qu'un article retenu possède une fiche non vide, ou qu'un article écarté n'en possède pas. Il écrit `qualite_ok` dans l'état ; `True` sur la branche « écarté » signifie que le rejet est cohérent, pas que l'article est pertinent. `False` signale une incohérence, sans interrompre automatiquement le graphe. Les tests observent les nœuds visités, les deux états finaux et un cas de fiche vide erronée. Ce contrôle ne vérifie ni la véracité du titre ni la qualité éditoriale.

## À vous de jouer

1. Remplacez le titre Python par un titre Rust. Quel chemin est exécuté ? Vérifiez-le avec `stream(..., stream_mode="updates")`.
2. Ajoutez un test où `controler_qualite` reçoit un article écarté avec une fiche non vide ; attendez `qualite_ok == False`.
3. Imaginez une règle de pertinence fondée sur plusieurs mots-clés. Quels faux positifs ou faux négatifs la règle actuelle évite-t-elle ou crée-t-elle ? Gardez la démo hors ligne.

**Suite :** [leçon 07 — Pydantic AI dans un graphe](../lesson_07_pydantic_in_langgraph/README.md) (à venir).

**Source officielle :** [LangGraph — Graph API (arêtes conditionnelles)](https://docs.langchain.com/oss/python/langgraph/graph-api).
