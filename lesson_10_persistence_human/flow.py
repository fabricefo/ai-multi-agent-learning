"""Checkpoint en mémoire et approbation explicite, sans publication."""

from typing import NotRequired, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class EtatValidation(TypedDict):
    theme: str
    previsualisation: NotRequired[str]
    decision: NotRequired[str]


def preparer_brouillon(etat: EtatValidation) -> dict[str, str]:
    return {"previsualisation": f"Brouillon fictif : {etat['theme']}."}


def demander_accord(etat: EtatValidation) -> dict[str, str]:
    """Pas d'effet externe : cette fonction est rejouée lors de la reprise."""
    reponse = interrupt({"previsualisation": etat["previsualisation"]})
    approuve = (type(reponse) is dict and set(reponse) == {"approved"}
                and type(reponse["approved"]) is bool
                and reponse["approved"] is True)
    return {"decision": "approuve" if approuve else "refuse"}


def construire_graphe():
    graphe = StateGraph(EtatValidation)
    graphe.add_node("preparer_brouillon", preparer_brouillon)
    graphe.add_node("demander_accord", demander_accord)
    graphe.add_edge(START, "preparer_brouillon")
    graphe.add_edge("preparer_brouillon", "demander_accord")
    graphe.add_edge("demander_accord", END)
    return graphe.compile(checkpointer=InMemorySaver())


def reprendre(graphe, config: dict, reponse: object) -> EtatValidation:
    """Normaliser les valeurs que LangGraph 1.3.6 ne transmet pas à interrupt.

    Une map vide est interprétée comme une map d'identifiants d'interrupt ;
    None ne peut pas servir de valeur de reprise. Les deux deviennent un refus.
    """
    valeur = {"approved": False} if reponse is None or reponse == {} else reponse
    return graphe.invoke(Command(resume=valeur), config)


def main() -> None:
    graphe = construire_graphe()
    config = {"configurable": {"thread_id": "exemple-approbation"}}
    pause = graphe.invoke({"theme": "python"}, config)
    print(f"Prévisualisation : {pause['previsualisation']}")
    print("En attente d'une réponse humaine explicite.")
    suite = graphe.invoke(Command(resume={"approved": True}), config)
    print(f"Décision : {suite['decision']} (aucune publication)")


if __name__ == "__main__":
    main()
