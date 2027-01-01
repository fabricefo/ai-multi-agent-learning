"""Tracer explicitement le flux fictif de la leçon 05, sans LLM."""

import argparse
import os

from langsmith import tracing_context

from lesson_05_langgraph_flow.flow import construire_graphe


def executer_veille(*, exporter: bool = False) -> str:
    """Exécute le graphe ; export LangSmith seulement sur demande explicite."""
    if exporter and not os.getenv("LANGSMITH_API_KEY"):
        raise ValueError("Export demandé : fournir LANGSMITH_API_KEY dans l'environnement.")

    # Ce contexte désactive les traces pour cette exécution même si le shell
    # définit globalement LANGSMITH_TRACING=true. Il ne couvre pas d'autres appels.
    with tracing_context(enabled=exporter):
        resultat = construire_graphe().invoke(
            {"theme": "python"},
            config={
                "run_name": "veille-fictive",
                "tags": ["cours", "demo-fictive"],
                "metadata": {"scenario": "veille-python"},
            },
        )
    return resultat["fiche"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Observer la veille fictive avec LangSmith")
    parser.add_argument("--trace", action="store_true", help="exporter la trace vers LangSmith (nécessite une clé)")
    args = parser.parse_args()
    print(executer_veille(exporter=args.trace))


if __name__ == "__main__":
    main()
