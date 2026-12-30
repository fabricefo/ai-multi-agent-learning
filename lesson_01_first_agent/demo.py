"""Démo hors ligne par défaut ; appel réel uniquement sur demande explicite."""

import argparse
import os

from pydantic_ai import Agent
from pydantic_ai.models.test import TestModel


QUESTION = "Quel sujet technique surveiller cette semaine ?"
REPONSE_TEST = "Surveille les nouveautés Python et vérifie les sources."
INSTRUCTIONS = "Tu aides à préparer une veille tech ; ne présente pas d'information non vérifiée comme un fait."


def creer_agent(*, reel: bool = False) -> Agent:
    if reel:
        modele = os.environ.get("TECH_WATCH_MODEL", "")
        if not modele.startswith("openai:") or not os.environ.get("OPENAI_API_KEY"):
            raise ValueError("Mode réel : définir TECH_WATCH_MODEL=openai:<modèle> et OPENAI_API_KEY.")
        return Agent(modele, instructions=INSTRUCTIONS)
    return Agent(TestModel(custom_output_text=REPONSE_TEST), instructions=INSTRUCTIONS)


def main() -> None:
    parser = argparse.ArgumentParser(description="Démo d'un agent de veille tech")
    parser.add_argument("--real", action="store_true", help="Appel payant possible : clé et modèle requis")
    args = parser.parse_args()
    resultat = creer_agent(reel=args.real).run_sync(QUESTION)
    print(resultat.output)


if __name__ == "__main__":
    main()
