"""Contrats du projet final : exécution hors ligne, pause et reprise explicite."""
import json

import pytest
from pydantic import ValidationError
from pydantic_ai import ModelResponse, ToolCallPart, UserPromptPart, models
from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from lesson_12_final_project.project import Article, construire_graphe, demarrer, reprendre


@pytest.fixture(autouse=True)
def interdire_modeles_reels(monkeypatch):
    monkeypatch.setattr(models, "ALLOW_MODEL_REQUESTS", False)


def config(nom):
    return {"configurable": {"thread_id": nom}}


def test_accord_explicite_deux_agents_outil_handoff_et_checkpoint():
    appels = []

    def analyse(messages, info):
        retours = [p for m in messages for p in m.parts if isinstance(p, ToolReturnPart)]
        if not retours:
            appels.append("outil")
            return ModelResponse(parts=[ToolCallPart("lire_fiche", {"theme": "python"})])
        fiche = retours[-1].content
        appels.append("analyste")
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "theme": "python", "titre": fiche["titre"], "source": fiche["source"],
            "constat": fiche["contenu"], "score": 5,
        })])

    def redaction(messages, info):
        prompt = next(p.content for p in messages[-1].parts if isinstance(p, UserPromptPart))
        transfert = json.loads(prompt)
        appels.append("redacteur")
        assert set(transfert) == {"theme", "titre", "source", "constat", "score"}
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "titre": transfert["titre"], "texte": transfert["constat"],
            "source": transfert["source"],
        })])

    graphe = construire_graphe(modele_analyste=FunctionModel(analyse), modele_redacteur=FunctionModel(redaction))
    pause = demarrer(graphe, ["python"], config("accord"))
    assert appels == ["outil", "analyste", "redacteur"]
    assert "__interrupt__" in pause and "decision" not in pause
    assert pause["previsualisation"][0]["titre"] == "Types en Python"
    assert graphe.get_state(config("accord")).next == ("demander_accord",)
    suite = reprendre(graphe, config("accord"), {"approved": True})
    assert suite["decision"] == "approuve"
    assert suite["previsualisation"] == pause["previsualisation"]
    assert "publication" not in suite
    assert appels == ["outil", "analyste", "redacteur"]
    with pytest.raises(ValueError, match="Aucune approbation"):
        reprendre(graphe, config("accord"), {"approved": True})
    with pytest.raises(ValueError, match="déjà utilisé"):
        demarrer(graphe, ["agents"], config("accord"))
    with pytest.raises(ValueError, match="Aucune approbation"):
        reprendre(graphe, config("autre-thread"), {"approved": True})


@pytest.mark.parametrize("reponse", [{"approved": False}, {"approved": 1}, {}, None, True, {"approved": True, "extra": 1}])
def test_refus_ferme_par_defaut(reponse):
    graphe = construire_graphe()
    pause = demarrer(graphe, ["python"], config("refus"))
    assert "__interrupt__" in pause
    suite = reprendre(graphe, config("refus"), reponse)
    assert suite["decision"] == "refuse"
    assert "publication" not in suite


def test_saisie_invalide_et_sortie_invalide():
    with pytest.raises(ValidationError):
        demarrer(construire_graphe(), ["python", "", "python"], config("vide"))
    with pytest.raises(ValidationError):
        Article(titre="", source="source", contenu="texte")

    def analyse_invalide(messages, info):
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "theme": "python", "titre": "T", "source": "S", "constat": "C", "score": 99,
        })])

    pause = demarrer(construire_graphe(modele_analyste=FunctionModel(analyse_invalide)), ["python"], config("sortie"))
    assert pause["resultats_tries"][0]["statut"] == "echec"
    assert pause["previsualisation"] == []


def test_echec_partiel_et_gate_faible_sans_redaction():
    appels = []

    def redaction(messages, info):
        prompt = next(p.content for p in messages[-1].parts if isinstance(p, UserPromptPart))
        appels.append(json.loads(prompt)["theme"])
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "titre": "Types en Python", "texte": "Types et validations en Python.",
            "source": "Bulletin fictif A",
        })])

    graphe = construire_graphe(modele_redacteur=FunctionModel(redaction))
    pause = demarrer(graphe, ["rust", "python", "agents", "inconnu"], config("partiel"))
    assert [r["theme"] for r in pause["resultats_tries"]] == ["rust", "python", "agents", "inconnu"]
    assert [r["statut"] for r in pause["resultats_tries"]] == ["echec", "pret", "ecarte", "echec"]
    assert appels == ["python"]
    assert len(pause["previsualisation"]) == 1
    assert reprendre(graphe, config("partiel"), {"approved": False})["decision"] == "refuse"


def test_erreur_agent_isolee_par_theme():
    from lesson_12_final_project.project import _modele_analyste

    def analyse(messages, info):
        prompt = next(p.content for m in messages for p in m.parts if isinstance(p, UserPromptPart))
        if prompt == "agents" and any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts):
            return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
                "theme": "agents", "titre": "Agents débutants", "source": "Bulletin fictif B",
                "constat": "Texte", "score": 99,
            })])
        return _modele_analyste(messages, info)

    graphe = construire_graphe(modele_analyste=FunctionModel(analyse))
    pause = demarrer(graphe, ["agents", "python"], config("erreur-agent"))
    assert [r["statut"] for r in pause["resultats_tries"]] == ["echec", "pret"]
    assert pause["resultats_tries"][0]["detail"] == "Erreur de l'agent analyste."
    assert len(pause["previsualisation"]) == 1
    assert graphe.get_state(config("erreur-agent")).next == ("demander_accord",)


def test_erreur_redacteur_isolee_sans_brouillon():
    def redaction_invalide(messages, info):
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
            "titre": "", "texte": "Texte", "source": "Bulletin fictif A",
        })])

    graphe = construire_graphe(modele_redacteur=FunctionModel(redaction_invalide))
    pause = demarrer(graphe, ["python", "agents"], config("erreur-redacteur"))
    assert [r["statut"] for r in pause["resultats_tries"]] == ["echec", "ecarte"]
    assert pause["resultats_tries"][0]["detail"] == "Erreur de l'agent rédacteur."
    assert pause["previsualisation"] == []
    assert reprendre(graphe, config("erreur-redacteur"), {"approved": True})["decision"] == "refuse"


def test_exception_imprevue_du_modele_reste_locale():
    from lesson_12_final_project.project import _modele_analyste

    def analyse(messages, info):
        prompt = next(p.content for m in messages for p in m.parts if isinstance(p, UserPromptPart))
        if prompt == "agents":
            raise RuntimeError("ne jamais montrer ce message")
        return _modele_analyste(messages, info)

    graphe = construire_graphe(modele_analyste=FunctionModel(analyse))
    pause = demarrer(graphe, ["agents", "python"], config("panne-modele"))
    assert [r["statut"] for r in pause["resultats_tries"]] == ["echec", "pret"]
    assert pause["resultats_tries"][0]["detail"] == "Erreur de l'agent analyste."
    assert "ne jamais montrer" not in str(pause)
    assert len(pause["previsualisation"]) == 1


def test_exception_imprevue_du_redacteur_reste_locale():
    def redaction(messages, info):
        raise RuntimeError("ne jamais montrer ce message")

    graphe = construire_graphe(modele_redacteur=FunctionModel(redaction))
    pause = demarrer(graphe, ["python", "agents"], config("panne-redacteur"))
    assert [r["statut"] for r in pause["resultats_tries"]] == ["echec", "ecarte"]
    assert pause["resultats_tries"][0]["detail"] == "Erreur de l'agent rédacteur."
    assert "ne jamais montrer" not in str(pause)
    assert pause["previsualisation"] == []


def test_approbation_interdite_sans_preview_et_aucun_effet_externe(monkeypatch):
    import builtins
    import socket

    def interdit(*args, **kwargs):
        raise AssertionError("Effet externe interdit")

    graphe = construire_graphe()
    monkeypatch.setattr(builtins, "open", interdit)
    monkeypatch.setattr(socket, "create_connection", interdit)
    pause = demarrer(graphe, ["inconnu"], config("sans-brouillon"))
    assert pause["previsualisation"] == []
    suite = reprendre(graphe, config("sans-brouillon"), {"approved": True})
    assert suite["decision"] == "refuse"
