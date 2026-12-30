"""Le modèle de test n'appelle aucun fournisseur distant."""

import pytest

from lesson_01_first_agent.demo import QUESTION, creer_agent


def test_agent_hors_ligne_sans_cle(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("TECH_WATCH_MODEL", raising=False)
    resultat = creer_agent().run_sync(QUESTION)
    assert resultat.output == "Surveille les nouveautés Python et vérifie les sources."


def test_mode_reel_refuse_sans_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("TECH_WATCH_MODEL", raising=False)
    with pytest.raises(ValueError, match="TECH_WATCH_MODEL"):
        creer_agent(reel=True)
