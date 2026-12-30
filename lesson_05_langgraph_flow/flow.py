"""Deux étapes déterministes de veille dans un StateGraph LangGraph."""

from typing import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph


class EtatVeille(TypedDict):
    """Les nœuds ajoutent seulement leurs propres champs à l'état partagé."""

    theme: str
    titre: NotRequired[str]
    fiche: NotRequired[str]


def selectionner_article(etat: EtatVeille) -> dict[str, str]:
    """Catalogue fictif, fixé en mémoire pour éviter tout accès réseau."""
    titres = {"python": "Types en Python", "agents": "Tester un agent"}
    return {"titre": titres.get(etat["theme"], "")}


def rediger_fiche(etat: EtatVeille) -> dict[str, str]:
    """Lire le titre produit par le premier nœud, puis produire la fiche."""
    titre = etat["titre"]
    theme = etat["theme"]
    return {"fiche": (f"À lire : {titre} (thème : {theme})." if titre
                      else f"Aucun article pour {theme}.")}


def construire_graphe():
    graphe = StateGraph(EtatVeille)
    graphe.add_node("selectionner_article", selectionner_article)
    graphe.add_node("rediger_fiche", rediger_fiche)
    graphe.add_edge(START, "selectionner_article")
    graphe.add_edge("selectionner_article", "rediger_fiche")
    graphe.add_edge("rediger_fiche", END)
    return graphe.compile()


def main() -> None:
    resultat = construire_graphe().invoke({"theme": "python"})
    print(resultat["fiche"])


if __name__ == "__main__":
    main()
