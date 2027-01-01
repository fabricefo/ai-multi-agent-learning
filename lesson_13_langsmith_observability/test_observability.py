"""Les tests ne transmettent jamais une vraie trace à LangSmith."""

from contextlib import contextmanager

import pytest

from lesson_13_langsmith_observability import observability


def test_execution_locale_meme_si_tracing_global(monkeypatch):
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    assert observability.executer_veille() == "À lire : Types en Python (thème : python)."


def test_export_exige_cle_avant_execution(monkeypatch):
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    with pytest.raises(ValueError, match="LANGSMITH_API_KEY"):
        observability.executer_veille(exporter=True)


def test_contexte_inactif_par_defaut(monkeypatch):
    activations = []

    @contextmanager
    def faux_contexte(*, enabled):
        activations.append(enabled)
        yield

    class FauxGraphe:
        def invoke(self, etat, config):
            return {"fiche": "fiche fictive"}

    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setattr(observability, "tracing_context", faux_contexte)
    # Le faux contexte ne désactive pas réellement le SDK : on remplace aussi
    # le graphe pour qu'aucun appel réseau ne puisse partir pendant ce test.
    monkeypatch.setattr(observability, "construire_graphe", lambda: FauxGraphe())
    assert observability.executer_veille() == "fiche fictive"
    assert activations == [False]


def test_export_explicitement_active_sans_reseau(monkeypatch):
    activations = []
    configurations = []

    @contextmanager
    def faux_contexte(*, enabled):
        activations.append(enabled)
        yield

    class FauxGraphe:
        def invoke(self, etat, config):
            configurations.append((etat, config))
            return {"fiche": "fiche fictive"}

    monkeypatch.setenv("LANGSMITH_API_KEY", "cle-fictive-non-envoyee")
    monkeypatch.setattr(observability, "tracing_context", faux_contexte)
    monkeypatch.setattr(observability, "construire_graphe", lambda: FauxGraphe())
    assert observability.executer_veille(exporter=True) == "fiche fictive"
    assert activations == [True]
    assert configurations[0][0] == {"theme": "python"}
    assert configurations[0][1]["tags"] == ["cours", "demo-fictive"]
    assert configurations[0][1]["metadata"] == {"scenario": "veille-python"}
