"""Projet final : veille fictive, deux agents exécutés, approbation sans publication."""

import json
import operator
from typing import Annotated, NotRequired, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send, interrupt
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_ai import Agent, ModelMessage, ModelResponse, RunContext, ToolCallPart, UserPromptPart, models
from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

# Le projet final n'accepte jamais un fournisseur réel, y compris si un modèle est injecté.
models.ALLOW_MODEL_REQUESTS = False


class Article(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    titre: str = Field(min_length=1)
    source: str = Field(min_length=1)
    contenu: str = Field(min_length=1)


class Analyse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    theme: str = Field(min_length=1)
    titre: str = Field(min_length=1)
    source: str = Field(min_length=1)
    constat: str = Field(min_length=1)
    score: int = Field(ge=0, le=5)


class Brouillon(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    titre: str = Field(min_length=1)
    texte: str = Field(min_length=1)
    source: str = Field(min_length=1)


class Saisie(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    themes: list[str] = Field(min_length=1)

    @field_validator("themes")
    @classmethod
    def valider_themes(cls, themes: list[str]) -> list[str]:
        if any(not theme.strip() or theme != theme.strip() for theme in themes) or len(set(themes)) != len(themes):
            raise ValueError("Thèmes non vides, sans espaces superflus et distincts requis")
        return themes


# Données de démonstration uniquement, en mémoire : ni dépôt externe ni lecture fichier.
FICHES = {
    "python": Article(titre="Types en Python", source="Bulletin fictif A", contenu="Types et validations en Python."),
    "agents": Article(titre="Agents débutants", source="Bulletin fictif B", contenu="Brève introduction sans exemple vérifiable."),
}


class Resultat(TypedDict):
    index: int
    theme: str
    statut: str
    detail: str
    brouillon: NotRequired[dict]


class Etat(TypedDict):
    themes: list[str]
    resultats: Annotated[list[Resultat], operator.add]
    resultats_tries: NotRequired[list[Resultat]]
    previsualisation: NotRequired[list[dict]]
    decision: NotRequired[str]


class Travail(TypedDict):
    index: int
    theme: str


analyste = Agent("test", deps_type=dict, output_type=Analyse,
                 instructions="Consulte la fiche fictive avec l'outil ; analyse la qualité, sans rédiger.")
redacteur = Agent("test", output_type=Brouillon,
                  instructions="Rédige une prévisualisation uniquement depuis l'analyse typée ; ne publie rien.")


@analyste.tool
def lire_fiche(ctx: RunContext[dict], theme: str) -> dict:
    """Outil local effectivement appelé par l'agent analyste."""
    return ctx.deps[theme].model_dump()


def _prompt(messages: list[ModelMessage]) -> str:
    # Après un appel d'outil, le dernier message contient son retour, pas le prompt.
    return next(part.content for message in messages for part in message.parts
                if isinstance(part, UserPromptPart))


def _modele_analyste(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    theme = _prompt(messages)
    for message in reversed(messages):
        for part in reversed(message.parts):
            if isinstance(part, ToolReturnPart) and part.tool_name == "lire_fiche":
                fiche = Article.model_validate(part.content)
                return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
                    "theme": theme, "titre": fiche.titre, "source": fiche.source,
                    "constat": fiche.contenu, "score": 4 if theme == "python" else 1,
                })])
    return ModelResponse(parts=[ToolCallPart("lire_fiche", {"theme": theme})])


def _modele_redacteur(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    analyse = Analyse.model_validate_json(_prompt(messages))
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {
        "titre": analyse.titre, "texte": analyse.constat, "source": analyse.source,
    })])


def construire_graphe(modele_analyste=None, modele_redacteur=None):
    """Injecter des FunctionModel pour observer les deux agents ; checkpoint isolé par graphe."""
    analyse_model = modele_analyste if modele_analyste is not None else FunctionModel(_modele_analyste)
    redaction_model = modele_redacteur if modele_redacteur is not None else FunctionModel(_modele_redacteur)

    def distribuer(etat: Etat) -> list[Send]:
        return [Send("traiter_theme", {"index": i, "theme": theme})
                for i, theme in enumerate(etat["themes"])]

    def traiter_theme(travail: Travail) -> dict:
        theme = travail["theme"]
        commun = {"index": travail["index"], "theme": theme}
        fiche = FICHES.get(theme)
        if fiche is None:
            return {"resultats": [{**commun, "statut": "echec", "detail": "Aucune fiche fictive."}]}
        try:
            analyse = analyste.run_sync(theme, deps={theme: fiche}, model=analyse_model).output
        except Exception:
            # Frontière du worker : même un modèle injecté qui plante ne bloque pas les autres thèmes.
            # Ne jamais exposer le contenu potentiellement sensible d'une exception du modèle.
            return {"resultats": [{**commun, "statut": "echec", "detail": "Erreur de l'agent analyste."}]}
        # Vérification métier après validation Pydantic : un modèle ne peut substituer une source.
        if (analyse.theme != theme or analyse.titre != fiche.titre or
                analyse.source != fiche.source or analyse.constat != fiche.contenu):
            return {"resultats": [{**commun, "statut": "echec", "detail": "Analyse incohérente."}]}
        if analyse.score < 3:
            return {"resultats": [{**commun, "statut": "ecarte", "detail": "Qualité insuffisante."}]}
        try:
            brouillon = redacteur.run_sync(analyse.model_dump_json(), model=redaction_model).output
        except Exception:
            # Même politique d'isolation pour le second agent, sans message d'erreur brut.
            return {"resultats": [{**commun, "statut": "echec", "detail": "Erreur de l'agent rédacteur."}]}
        if brouillon.titre != analyse.titre or brouillon.source != analyse.source:
            return {"resultats": [{**commun, "statut": "echec", "detail": "Brouillon incohérent."}]}
        return {"resultats": [{**commun, "statut": "pret", "detail": "Prévisualisation locale.",
                                "brouillon": brouillon.model_dump()}]}

    def agreger(etat: Etat) -> dict:
        resultats = sorted(etat["resultats"], key=lambda item: item["index"])
        if ([r["index"] for r in resultats] != list(range(len(etat["themes"]))) or
                any(r["theme"] != etat["themes"][r["index"]] for r in resultats)):
            raise ValueError("Résultats incomplets ou incohérents")
        return {"resultats_tries": resultats,
                "previsualisation": [r["brouillon"] for r in resultats if r["statut"] == "pret"]}

    def demander_accord(etat: Etat) -> dict:
        # Le nœud peut être rejoué à la reprise : aucun effet externe ici.
        reponse = interrupt({"previsualisation": etat["previsualisation"]})
        valide = (type(reponse) is dict and set(reponse) == {"approved"}
                  and reponse["approved"] is True and type(reponse["approved"]) is bool)
        return {"decision": "approuve" if valide and etat["previsualisation"] else "refuse"}

    graphe = StateGraph(Etat)
    graphe.add_node("traiter_theme", traiter_theme)
    graphe.add_node("agreger", agreger)
    graphe.add_node("demander_accord", demander_accord)
    graphe.add_conditional_edges(START, distribuer, ["traiter_theme"])
    graphe.add_edge("traiter_theme", "agreger")
    graphe.add_edge("agreger", "demander_accord")
    graphe.add_edge("demander_accord", END)
    return graphe.compile(checkpointer=InMemorySaver())


def demarrer(graphe, themes: list[str], config: dict) -> Etat:
    saisie = Saisie.model_validate({"themes": themes})
    if graphe.get_state(config).values:
        raise ValueError("thread_id déjà utilisé ; choisir un nouvel identifiant")
    return graphe.invoke({"themes": saisie.themes, "resultats": []}, config)


def reprendre(graphe, config: dict, reponse: object) -> Etat:
    """Ne reprendre que le thread suspendu ; toute réponse non strictement vraie refuse."""
    if graphe.get_state(config).next != ("demander_accord",):
        raise ValueError("Aucune approbation en attente pour ce thread")
    # LangGraph traite {} comme une map d'identifiants d'interrupt et None comme absence.
    valeur = {"approved": False} if reponse is None or reponse == {} else reponse
    return graphe.invoke(Command(resume=valeur), config)


def main() -> None:
    models.ALLOW_MODEL_REQUESTS = False
    for nom, accord in (("demo-accord", True), ("demo-refus", False)):
        graphe = construire_graphe()
        config = {"configurable": {"thread_id": nom}}
        pause = demarrer(graphe, ["python", "agents", "inconnu"], config)
        suite = reprendre(graphe, config, {"approved": accord})
        print(json.dumps({"scenario": nom, "resultats": pause["resultats_tries"],
                          "previsualisation": pause["previsualisation"],
                          "decision": suite["decision"], "publication": "aucune"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
