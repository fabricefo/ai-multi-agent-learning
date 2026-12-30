# Leçon 12 — projet final : veille tech fictive

Cette synthèse réassemble les **motifs** des leçons précédentes dans un module autonome : outil et dépendances locales ([04](../lesson_04_dependencies_and_tests/README.md)), sortie Pydantic et transfert entre deux vrais agents ([07](../lesson_07_pydantic_in_langgraph/README.md), [08](../lesson_08_two_agents/README.md)), `Send` et réducteur ([09](../lesson_09_parallel_orchestration/README.md)), checkpoint et approbation ([10](../lesson_10_persistence_human/README.md)). Le code ne dépend pas des implémentations des autres leçons : on peut suivre tout le trajet dans `project.py`.

```text
thèmes validés
    │
    └─ Send(index, thème) ──┬─ fiche absente → échec local ─────────┐
                           ├─ agent analyste → outil lire_fiche     │
                           │      └─ Analyse typée (score 0..5)    │
                           │          ├─ score < 3 → écarté ───────┤
                           │          └─ agent rédacteur            │
                           │             (Analyse → Brouillon typé) │
                           └─ un worker par thème                  │
                                                                  ▼
                         réducteur + tri par index → prévisualisation
                                                │
                    InMemorySaver / thread_id → interrupt (pause)
                                                │
                               Command(resume={"approved": True/False})
                                                │
                          décision locale : approuvé / refusé → FIN
                                          (jamais de publication)
```

Les agents `analyste` et `redacteur` sont deux objets `pydantic_ai.Agent` distincts, réellement exécutés avec `run_sync` dans les workers du graphe. Le premier appelle effectivement l'outil `lire_fiche`, qui retourne une fiche du catalogue en mémoire. Son `Analyse` validée par Pydantic est la **seule entrée** du second. Les `FunctionModel` déterministes simulent leurs propositions de sorties ; ils ne sont **pas** des LLM et leur score ne prouve aucune qualité réelle. Les champs obligatoires, types stricts et bornes du score sont contrôlés, puis les champs de source/titre sont confrontés à la fiche locale. Le contrôle qualité écarte les scores inférieurs à 3 avant rédaction. Les erreurs de validation ou d'exécution de l'un des agents sont converties en échec **local au thème** (sans inclure le message brut de l'exception) : les autres branches continuent. Une fiche inconnue produit elle aussi un échec **par thème**, sans annuler les autres branches ; le réducteur additionne les résultats et le tri retrouve l'ordre de la saisie.

## Exécuter

Depuis la racine du dépôt, sans clé API :

```bash
uv run python -m lesson_12_final_project.project
uv run pytest -q lesson_12_final_project
```

La démo imprime deux scénarios JSON non interactifs : reprise explicitement approuvée puis refusée, avec une fiche prête, une écartée et une absente. La sortie ne contient que des **prévisualisations en mémoire et une décision** ; même « approuvé » ne déclenche aucun blog, écriture de fichier, requête réseau ni effet externe. `models.ALLOW_MODEL_REQUESTS = False` interdit les modèles distants ; les tests espionnent les appels réels des deux agents, le transfert typé, l'outil, les entrées/sorties invalides, les refus et l'échec partiel.

Le checkpoint `InMemorySaver` conserve l'état uniquement tant que **le même graphe compilé et le même processus** existent. Un `thread_id` neuf est nécessaire pour chaque exécution ; une reprise n'est autorisée qu'au nœud suspendu. Après redémarrage, la pause n'est pas récupérable. Ce n'est ni une authentification humaine ni une approbation durable : dans cette démo, les réponses sont simulées explicitement par le programme, et la qualité éditoriale réelle reste à vérifier par un humain. Aucun chemin de publication n'est fourni.

## À vous de jouer

1. Ajoutez un thème fictif au catalogue avec un score insuffisant. Quel agent est appelé et lequel ne l'est pas ? Écrivez un test qui le prouve.
2. Faites renvoyer une source différente par le modèle analyste. Vérifiez que le contrôle métier refuse cette analyse malgré sa sortie Pydantic valide.
3. Reprenez un thread avec `{"approved": False}`, puis avec `{"approved": True}` sur un **nouveau** thread. Dans les deux cas, expliquez pourquoi aucune publication n'a lieu.

Posez vos questions avant de concevoir une variante connectée à un service réel.

**Documentation officielle :** [Pydantic AI — agents](https://pydantic.dev/docs/ai/agents/overview/), [Pydantic AI — outils](https://pydantic.dev/docs/ai/tools-toolsets/tools/), [Pydantic AI — sorties structurées](https://pydantic.dev/docs/ai/core-concepts/output/), [Pydantic AI — FunctionModel](https://pydantic.dev/docs/ai/guides/testing/), [LangGraph — Send](https://docs.langchain.com/oss/python/langgraph/use-graph-api), [LangGraph — persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [LangGraph — human-in-the-loop](https://docs.langchain.com/oss/python/langgraph/interrupts).
