"""Assistant de veille : outils enregistrés et consigne locale chargée à la demande."""

from pathlib import Path

from pydantic_ai import Agent, ModelMessage, ModelResponse, TextPart, ToolCallPart
from pydantic_ai import models
from pydantic_ai.messages import ToolReturnPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

SKILLS = {"veille_python": Path(__file__).parent / "skills" / "veille_python.md"}
ARTICLES = (
    {"id": "py-101", "titre": "Valider des données avec Pydantic", "tags": ("python", "pydantic")},
    {"id": "rust-201", "titre": "Comprendre le compilateur Rust", "tags": ("rust",)},
)

agent = Agent(
    instructions="Tu es un assistant de veille tech. Charge la fiche avant de chercher les articles.",
)


@agent.tool_plain
def charger_skill(nom: str) -> str:
    """Charger une consigne markdown autorisée du projet par son nom exact."""
    if nom not in SKILLS:
        raise ValueError(f"Fiche inconnue : {nom}")
    return SKILLS[nom].read_text(encoding="utf-8")


@agent.tool_plain
def chercher_articles(mot_cle: str) -> list[dict[str, str]]:
    """Chercher dans le catalogue local, sans réseau ni clé API."""
    terme = mot_cle.casefold().strip()
    return [
        {"id": article["id"], "titre": article["titre"]}
        for article in ARTICLES
        if terme and terme in article["tags"]
    ]


def _dernier_retour(messages: list[ModelMessage]) -> ToolReturnPart | None:
    for message in reversed(messages):
        for part in reversed(message.parts):
            if isinstance(part, ToolReturnPart):
                return part
    return None


def modele_demo(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    """Simule la décision du modèle, mais exécute les vrais outils enregistrés."""
    outils = {tool.name for tool in info.function_tools}
    assert {"charger_skill", "chercher_articles"} <= outils
    retour = _dernier_retour(messages)
    if retour is None:
        return ModelResponse(parts=[ToolCallPart("charger_skill", {"nom": "veille_python"})])
    if retour.tool_name == "charger_skill":
        # Le mot-clé provient réellement du fichier chargé par l'outil.
        prefixe = "Mot-clé de veille : "
        ligne = next(line for line in str(retour.content).splitlines() if line.startswith(prefixe))
        mot_cle = ligne.removeprefix(prefixe).strip()
        return ModelResponse(parts=[ToolCallPart("chercher_articles", {"mot_cle": mot_cle})])
    if retour.tool_name == "chercher_articles":
        articles = retour.content
        assert isinstance(articles, list)
        return ModelResponse(
            parts=[TextPart("\n".join(f"{a['id']} — {a['titre']}" for a in articles) or "Aucun article.")]
        )
    raise AssertionError(f"Retour d'outil inattendu : {retour.tool_name}")


def faire_veille() -> str:
    """Démo entièrement locale : FunctionModel ne contacte aucun fournisseur."""
    return agent.run_sync("Quels articles suivre pour la veille Python ?", model=FunctionModel(modele_demo)).output


if __name__ == "__main__":
    models.ALLOW_MODEL_REQUESTS = False
    print(faire_veille())
