"""Une approbation explicite ne déclenche jamais de publication."""

import pytest
from langgraph.types import Command

from .flow import construire_graphe, reprendre


def test_pause_conserve_la_previsualisation_sans_approbation() -> None:
    graphe = construire_graphe()
    config = {"configurable": {"thread_id": "pause"}}
    etat = graphe.invoke({"theme": "python"}, config)
    assert etat["previsualisation"] == "Brouillon fictif : python."
    assert "decision" not in etat
    assert graphe.get_state(config).next == ("demander_accord",)
    assert len(etat["__interrupt__"]) == 1
    assert etat["__interrupt__"][0].value == {
        "previsualisation": "Brouillon fictif : python."
    }


@pytest.mark.parametrize("reponse", [
    {"approved": False}, {}, {"approved": 1}, {"approved": "true"},
    {"approved": True, "autre": 1}, True, None,
])
def test_refus_ou_reponse_malformee_rejette(reponse: object) -> None:
    graphe = construire_graphe()
    config = {"configurable": {"thread_id": "refus"}}
    graphe.invoke({"theme": "python"}, config)
    etat = reprendre(graphe, config, reponse)
    assert etat["decision"] == "refuse"
    assert etat["previsualisation"] == "Brouillon fictif : python."
    assert graphe.get_state(config).next == ()


def test_accord_explicite_et_isolation_des_threads() -> None:
    graphe = construire_graphe()
    premier = {"configurable": {"thread_id": "premier"}}
    second = {"configurable": {"thread_id": "second"}}
    graphe.invoke({"theme": "python"}, premier)
    graphe.invoke({"theme": "agents"}, second)
    etat = graphe.invoke(Command(resume={"approved": True}), premier)
    assert etat["decision"] == "approuve"
    assert etat["previsualisation"] == "Brouillon fictif : python."
    assert "decision" not in graphe.get_state(second).values
    assert graphe.get_state(second).next == ("demander_accord",)
    assert graphe.invoke(Command(resume={"approved": False}), second)["decision"] == "refuse"
