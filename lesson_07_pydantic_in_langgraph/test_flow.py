"""Contrat : l'agent produit la fiche à l'intérieur du graphe."""
import pytest
from pydantic import ValidationError
from pydantic_ai import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.exceptions import UnexpectedModelBehavior

from lesson_07_pydantic_in_langgraph.flow import Fiche, construire_graphe, exemple


def test_agent_invoque_dans_le_noeud_et_sortie_typee():
    appels: list[str] = []

    def faux_modele(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        appels.append(str(messages[-1].parts))
        assert len(info.output_tools) == 1
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "titre": "LangGraph : un graphe", "source": "Article fictif A", "priorite": 2,
        })])

    graphe = construire_graphe(FunctionModel(faux_modele))
    resultat = graphe.invoke({"article": exemple()})
    assert len(appels) == 1
    assert "Article fictif A" in appels[0]
    assert isinstance(resultat["fiche"], Fiche)
    assert resultat["fiche"].priorite == 2
    assert resultat["statut"] == "à relire"
    assert "publie" not in resultat


def test_sortie_invalide_refusee_par_l_agent():
    def invalide(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "titre": "Titre", "source": "Article fictif A", "priorite": 9,
        })])

    with pytest.raises(UnexpectedModelBehavior):
        construire_graphe(FunctionModel(invalide)).invoke({"article": exemple()})


def test_fiche_rejette_priorite_hors_contrat():
    with pytest.raises(ValidationError):
        Fiche(titre="X", source="Fictive", priorite=9)
