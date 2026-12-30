"""Veille tech : dépôt injecté par RunContext, substituable en test."""

from dataclasses import dataclass
from typing import Protocol

from pydantic_ai import Agent, RunContext, ModelMessage, ModelResponse, TextPart, ToolCallPart
from pydantic_ai import models
from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.function import AgentInfo, FunctionModel


class DepotArticles(Protocol):
    """Contrat minimal : le stockage réel peut être remplacé par un faux."""

    def titres_pour(self, theme: str) -> list[str]: ...


@dataclass
class DependancesVeille:
    depot: DepotArticles


class DepotLocal:
    """Implémentation en mémoire, sans réseau (à remplacer en production)."""

    def titres_pour(self, theme: str) -> list[str]:
        return ["Types en Python", "Tester un agent"] if theme == "python" else []


agent = Agent("test", deps_type=DependancesVeille, instructions="Consulte le dépôt pour une veille tech vérifiable.")


@agent.tool
async def lire_articles(ctx: RunContext[DependancesVeille], theme: str) -> list[str]:
    """Lire les titres du thème via le dépôt fourni pour ce run."""
    return ctx.deps.depot.titres_pour(theme)


def modele_demo(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    """Modèle déterministe : requête d'outil puis restitution de son retour."""
    assert "lire_articles" in {tool.name for tool in info.function_tools}
    for message in reversed(messages):
        for part in reversed(message.parts):
            if isinstance(part, ToolReturnPart) and part.tool_name == "lire_articles":
                assert isinstance(part.content, list)
                return ModelResponse(parts=[TextPart("; ".join(part.content) or "Aucun article.")])
    return ModelResponse(parts=[ToolCallPart("lire_articles", {"theme": "python"})])


def faire_veille(deps: DependancesVeille) -> str:
    """Le dépôt est transmis à chaque exécution ; pas de variable globale à remplacer."""
    return agent.run_sync("Quels articles Python suivre ?", deps=deps, model=FunctionModel(modele_demo)).output


if __name__ == "__main__":
    models.ALLOW_MODEL_REQUESTS = False
    print(faire_veille(DependancesVeille(depot=DepotLocal())))
