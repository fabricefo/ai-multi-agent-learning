"""Contrat : deux agents exécutés, transfert Analyse -> Brouillon, sans publication."""
import json
from pydantic_ai import ModelMessage, ModelResponse, ToolCallPart, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from lesson_08_two_agents.flow import Analyse, Brouillon, analyste, construire_graphe, exemple, redacteur


def _prompt(messages: list[ModelMessage]) -> str:
    return next(part.content for part in messages[-1].parts if isinstance(part, UserPromptPart))


def test_les_deux_agents_sont_appeles_et_le_transfert_est_type():
    appels: list[tuple[str, str]] = []

    def modele_analyse(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        prompt = _prompt(messages)
        appels.append(("analyse", prompt))
        assert json.loads(prompt)["titre"] == "Un outil de graphes"
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "sujet": "Graphes", "source": "Bulletin fictif B", "constat": "Un outil décrit des graphes",
            "pertinent": True,
        })])

    def modele_redaction(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        prompt = _prompt(messages)
        appels.append(("rédaction", prompt))
        assert json.loads(prompt) == Analyse(
            sujet="Graphes", source="Bulletin fictif B",
            constat="Un outil décrit des graphes", pertinent=True,
        ).model_dump()
        assert "Un outil de graphes" not in prompt  # pas de donnée brute à ce rôle
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "titre": "Graphes", "texte": "Un outil décrit des graphes (Bulletin fictif B).",
        })])

    resultat = construire_graphe(FunctionModel(modele_analyse), FunctionModel(modele_redaction)).invoke(
        {"article": exemple()}
    )
    assert analyste is not redacteur
    assert [role for role, _ in appels] == ["analyse", "rédaction"]
    assert isinstance(resultat["analyse"], Analyse)
    assert isinstance(resultat["brouillon"], Brouillon)
    assert resultat["statut"] == "brouillon à valider"
    assert "publication" not in resultat


def test_aucune_publication_meme_si_non_pertinent():
    def non_pertinent(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "sujet": "Graphes", "source": "Bulletin fictif B", "constat": "Sans intérêt",
            "pertinent": False,
        })])

    def redaction_interdite(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        raise AssertionError("Le rédacteur ne doit pas être appelé")

    resultat = construire_graphe(FunctionModel(non_pertinent), FunctionModel(redaction_interdite)).invoke(
        {"article": exemple()}
    )
    assert resultat["statut"] == "écarté"
    assert "brouillon" not in resultat
    assert "publication" not in resultat
