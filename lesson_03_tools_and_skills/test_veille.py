"""Tests sans clé, réseau ni modèle payant pour la leçon 03."""

import pytest
from pydantic_ai import models
from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from . import veille
from .veille import agent, charger_skill, chercher_articles, modele_demo

models.ALLOW_MODEL_REQUESTS = False


def test_skill_charge_depuis_markdown_et_liste_blanche() -> None:
    assert "Mot-clé de veille : pydantic" in charger_skill("veille_python")
    with pytest.raises(ValueError, match="Fiche inconnue"):
        charger_skill("../autre")


def test_recherche_locale() -> None:
    assert chercher_articles("PYDANTIC") == [
        {"id": "py-101", "titre": "Valider des données avec Pydantic"}
    ]
    assert chercher_articles("inconnu") == []


def test_modele_appelle_outils_et_lit_vraiment_la_fiche(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    fichier = tmp_path / "fiche.md"
    fichier.write_text("Mot-clé de veille : rust\n", encoding="utf-8")
    monkeypatch.setitem(veille.SKILLS, "veille_python", fichier)
    result = agent.run_sync("Veille tech", model=FunctionModel(modele_demo))
    retours = [
        part for message in result.all_messages() for part in message.parts
        if isinstance(part, ToolReturnPart)
    ]
    assert [part.tool_name for part in retours] == ["charger_skill", "chercher_articles"]
    assert retours[0].content == "Mot-clé de veille : rust\n"
    assert retours[1].content == [{"id": "rust-201", "titre": "Comprendre le compilateur Rust"}]
    assert result.output == "rust-201 — Comprendre le compilateur Rust"
