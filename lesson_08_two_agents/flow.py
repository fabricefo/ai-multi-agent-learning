"""Deux spécialistes Pydantic AI dans un graphe ; le brouillon reste local."""

import json
from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field
from pydantic_ai import Agent, ModelMessage, ModelResponse, ToolCallPart, UserPromptPart, models
from pydantic_ai.models.function import AgentInfo, FunctionModel


class Article(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    titre: str = Field(min_length=1)
    source: str = Field(min_length=1)
    contenu: str = Field(min_length=1)


class Analyse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    sujet: str = Field(min_length=1)
    source: str = Field(min_length=1)
    constat: str = Field(min_length=1)
    pertinent: bool


class Brouillon(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    titre: str = Field(min_length=1)
    texte: str = Field(min_length=1)


class Etat(TypedDict, total=False):
    article: Article
    analyse: Analyse
    brouillon: Brouillon
    statut: str


analyste = Agent(
    "test", output_type=Analyse,
    instructions="Analyse uniquement l'article de veille fictif : pertinence, source et constat. Aucune rédaction.",
)
redacteur = Agent(
    "test", output_type=Brouillon,
    instructions="Rédige uniquement un brouillon à partir de l'analyse transmise. Ne publie rien.",
)


def _prompt(messages: list[ModelMessage]) -> str:
    return next(part.content for part in messages[-1].parts if isinstance(part, UserPromptPart))


def _modele_analyste(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    article = Article.model_validate_json(_prompt(messages))
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
        "sujet": "Graphes", "source": article.source, "constat": article.contenu,
        "pertinent": "graphe" in article.contenu.lower(),
    })])


def _modele_redacteur(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    analyse = Analyse.model_validate_json(_prompt(messages))
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
        "titre": analyse.sujet, "texte": f"{analyse.constat} ({analyse.source}).",
    })])


def construire_graphe(modele_analyste=None, modele_redacteur=None):
    """Chaque agent a son modèle injectable ; seul Analyse franchit le handoff."""
    modele_analyste = modele_analyste if modele_analyste is not None else FunctionModel(_modele_analyste)
    modele_redacteur = modele_redacteur if modele_redacteur is not None else FunctionModel(_modele_redacteur)

    def analyser(etat: Etat) -> Etat:
        analyse = analyste.run_sync(etat["article"].model_dump_json(), model=modele_analyste).output
        return {"analyse": analyse}

    def router(etat: Etat) -> str:
        return "rediger" if etat["analyse"].pertinent else "ecarter"

    def rediger(etat: Etat) -> Etat:
        # Pas d'article brut dans le prompt du rédacteur : contrat de transfert typé.
        brouillon = redacteur.run_sync(etat["analyse"].model_dump_json(), model=modele_redacteur).output
        return {"brouillon": brouillon, "statut": "brouillon à valider"}

    def ecarter(etat: Etat) -> Etat:
        return {"statut": "écarté"}

    graphe = StateGraph(Etat)
    graphe.add_node("analyser", analyser)
    graphe.add_node("rediger", rediger)
    graphe.add_node("ecarter", ecarter)
    graphe.add_edge(START, "analyser")
    graphe.add_conditional_edges("analyser", router, {"rediger": "rediger", "ecarter": "ecarter"})
    graphe.add_edge("rediger", END)
    graphe.add_edge("ecarter", END)
    return graphe.compile()


def exemple() -> Article:
    return Article(titre="Un outil de graphes", source="Bulletin fictif B", contenu="Un outil décrit des graphes")


def main() -> None:
    models.ALLOW_MODEL_REQUESTS = False
    resultat = construire_graphe().invoke({"article": exemple()})
    print(json.dumps({
        "analyse": resultat["analyse"].model_dump(),
        "brouillon": resultat["brouillon"].model_dump() if "brouillon" in resultat else None,
        "statut": resultat["statut"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
