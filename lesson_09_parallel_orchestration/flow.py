"""Fan-out/fan-in de fiches fictives : aucune requête réseau ni LLM."""

import operator
from typing import Annotated, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class Result(TypedDict):
    index: int
    theme: str
    statut: str
    detail: str


class EtatVeille(TypedDict):
    themes: list[str]
    resultats: Annotated[list[Result], operator.add]
    resultats_tries: NotRequired[list[Result]]


class Travail(TypedDict):
    index: int
    theme: str


def distribuer(etat: EtatVeille) -> list[Send]:
    """Chaque worker reçoit son thème ET sa position initiale."""
    return [Send("traiter_theme", {"index": i, "theme": theme})
            for i, theme in enumerate(etat["themes"])]


def traiter_theme(travail: Travail) -> dict[str, list[Result]]:
    fiches = {"python": "Types en Python", "agents": "Tester un agent"}
    theme = travail["theme"]
    fiche = fiches.get(theme)
    resultat: Result = {
        "index": travail["index"], "theme": theme,
        "statut": "ok" if fiche else "echec",
        "detail": fiche if fiche else f"Aucune fiche fictive pour {theme}.",
    }
    return {"resultats": [resultat]}


def agreger(etat: EtatVeille) -> dict[str, list[Result]]:
    """Le réducteur additionne les listes ; l'index rétablit l'ordre d'entrée."""
    resultats = sorted(etat["resultats"], key=lambda item: item["index"])
    assert [r["index"] for r in resultats] == list(range(len(etat["themes"]))), (
        "Il faut exactement un résultat pour chaque thème d'entrée."
    )
    assert all(r["theme"] == etat["themes"][r["index"]] for r in resultats)
    return {"resultats_tries": resultats}


def construire_graphe():
    graphe = StateGraph(EtatVeille)
    graphe.add_node("traiter_theme", traiter_theme)
    graphe.add_node("agreger", agreger)
    graphe.add_conditional_edges(START, distribuer, ["traiter_theme"])
    graphe.add_edge("traiter_theme", "agreger")
    graphe.add_edge("agreger", END)
    return graphe.compile()


def main() -> None:
    etat = construire_graphe().invoke({"themes": ["python", "rust", "agents"]})
    for resultat in etat["resultats_tries"]:
        print(f"{resultat['index']} — {resultat['theme']} : "
              f"{resultat['statut']} — {resultat['detail']}")


if __name__ == "__main__":
    main()
