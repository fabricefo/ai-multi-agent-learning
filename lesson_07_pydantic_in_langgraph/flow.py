"""Une fiche de veille produite par un Agent Pydantic AI dans un nœud LangGraph."""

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


class Fiche(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    titre: str = Field(min_length=1)
    source: str = Field(min_length=1)
    priorite: int = Field(ge=1, le=5)


class Etat(TypedDict, total=False):
    article: Article
    fiche: Fiche
    statut: str


agent = Agent(
    "test", output_type=Fiche,
    instructions="Transforme un article fictif en fiche structurée. Ne publie rien.",
)


def _modele_fictif(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    """Double déterministe : le modèle propose une sortie à l'agent, qui la valide."""
    prompt = next(part.content for part in messages[-1].parts if isinstance(part, UserPromptPart))
    article = Article.model_validate_json(prompt)
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
        "titre": article.titre, "source": article.source, "priorite": 2,
    })])


def construire_graphe(modele=None):
    """Injecter un FunctionModel dans les tests pour observer le vrai run de l'agent."""
    modele = modele if modele is not None else FunctionModel(_modele_fictif)

    def produire_fiche(etat: Etat) -> Etat:
        fiche = agent.run_sync(etat["article"].model_dump_json(), model=modele).output
        return {"fiche": fiche}

    def attendre_relecture(etat: Etat) -> Etat:
        return {"statut": "à relire"}

    graphe = StateGraph(Etat)
    graphe.add_node("agent_fiche", produire_fiche)
    graphe.add_node("relecture", attendre_relecture)
    graphe.add_edge(START, "agent_fiche")
    graphe.add_edge("agent_fiche", "relecture")
    graphe.add_edge("relecture", END)
    return graphe.compile()


def exemple() -> Article:
    return Article(titre="Un outil de graphes", source="Article fictif A")


def main() -> None:
    models.ALLOW_MODEL_REQUESTS = False
    resultat = construire_graphe().invoke({"article": exemple()})
    print(json.dumps({"fiche": resultat["fiche"].model_dump(), "statut": resultat["statut"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
