"""Routage par pertinence et contrôle qualité explicite, sans API."""

import re
from typing import Literal, NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph


class EtatVeille(TypedDict):
    theme: str
    titre: str
    pertinent: NotRequired[bool]
    fiche: NotRequired[str]
    decision: NotRequired[str]
    qualite_ok: NotRequired[bool]


def evaluer_pertinence(etat: EtatVeille) -> dict[str, bool]:
    """Critère pédagogique : le thème apparaît comme mot entier dans le titre."""
    mots = re.findall(r"\w+", etat["titre"].casefold())
    return {"pertinent": etat["theme"].casefold() in mots}


def choisir_chemin(etat: EtatVeille) -> Literal["rediger_fiche", "ignorer_article"]:
    return "rediger_fiche" if etat["pertinent"] else "ignorer_article"


def rediger_fiche(etat: EtatVeille) -> dict[str, str]:
    return {"fiche": f"À lire : {etat['titre']}.", "decision": "retenu"}


def ignorer_article(etat: EtatVeille) -> dict[str, str]:
    return {"fiche": "", "decision": "écarté"}


def controler_qualite(etat: EtatVeille) -> dict[str, bool]:
    """Vérifier le résultat final, y compris qu'un rejet n'a pas de fiche."""
    if etat["pertinent"]:
        valide = etat["decision"] == "retenu" and bool(etat["fiche"].strip())
    else:
        valide = etat["decision"] == "écarté" and etat["fiche"] == ""
    return {"qualite_ok": valide}


def construire_graphe():
    graphe = StateGraph(EtatVeille)
    graphe.add_node("evaluer_pertinence", evaluer_pertinence)
    graphe.add_node("rediger_fiche", rediger_fiche)
    graphe.add_node("ignorer_article", ignorer_article)
    graphe.add_node("controler_qualite", controler_qualite)
    graphe.add_edge(START, "evaluer_pertinence")
    graphe.add_conditional_edges(
        "evaluer_pertinence", choisir_chemin,
        {"rediger_fiche": "rediger_fiche", "ignorer_article": "ignorer_article"},
    )
    graphe.add_edge("rediger_fiche", "controler_qualite")
    graphe.add_edge("ignorer_article", "controler_qualite")
    graphe.add_edge("controler_qualite", END)
    return graphe.compile()


def main() -> None:
    graphe = construire_graphe()
    for titre in ("Types en Python", "Rust pour débutants"):
        resultat = graphe.invoke({"theme": "python", "titre": titre})
        print(f"{titre} : {resultat['decision']} (qualité : {resultat['qualite_ok']})")


if __name__ == "__main__":
    main()
