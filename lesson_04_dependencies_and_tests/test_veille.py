"""Tests déterministes du dépôt injecté et de la boucle d'outils."""

from dataclasses import dataclass, field

from pydantic_ai import models
from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

from .veille import DependancesVeille, agent, faire_veille, modele_demo

models.ALLOW_MODEL_REQUESTS = False


@dataclass
class FauxDepot:
    appels: list[str] = field(default_factory=list)

    def titres_pour(self, theme: str) -> list[str]:
        self.appels.append(theme)
        return ["Article factice : injection"]


def test_faux_depot_injecte_dans_runcontext() -> None:
    depot = FauxDepot()
    deps = DependancesVeille(depot=depot)
    assert faire_veille(deps) == "Article factice : injection"
    assert depot.appels == ["python"]


def test_override_deps_et_modele_dans_un_bloc() -> None:
    depot = FauxDepot()
    with agent.override(deps=DependancesVeille(depot), model=FunctionModel(modele_demo)):
        result = agent.run_sync("Quels articles suivre ?")
    assert result.output == "Article factice : injection"
    retours = [
        part for message in result.all_messages() for part in message.parts
        if isinstance(part, ToolReturnPart)
    ]
    assert len(retours) == 1
    assert retours[0].tool_name == "lire_articles"
    assert retours[0].content == ["Article factice : injection"]
    assert depot.appels == ["python"]


def test_testmodel_exerce_aussi_le_vrai_outil() -> None:
    depot = FauxDepot()
    # TestModel fabrique ses propres arguments depuis le schéma (pas « python »).
    result = agent.run_sync("Veille", deps=DependancesVeille(depot), model=TestModel())
    assert result.output
    assert len(depot.appels) == 1
    assert depot.appels[0] == "a"
