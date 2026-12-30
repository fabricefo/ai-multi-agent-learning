"""Une fiche de veille validée par Pydantic, sans réseau ni LLM distant."""

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from pydantic_ai import Agent
from pydantic_ai.models.test import TestModel


class FicheVeille(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    titre: str = Field(min_length=1)
    source: str = Field(min_length=1)
    priorite: int = Field(ge=1, le=5)


FICHE_EXEMPLE = {
    "titre": "Comprendre les API HTTP",
    "source": "Exemple fictif, non vérifié",
    "priorite": 3,
}


def creer_agent() -> Agent:
    # TestModel fournit des arguments prédéfinis au type de sortie demandé.
    return Agent(
        TestModel(custom_output_args=FICHE_EXEMPLE),
        output_type=FicheVeille,
        instructions="Prépare une fiche de veille tech ; n'invente pas de source réelle.",
    )


def main() -> None:
    resultat = creer_agent().run_sync("Prépare une fiche sur les API HTTP")
    fiche = resultat.output
    print(f"{fiche.titre} | source : {fiche.source} | priorité : {fiche.priorite}")

    try:
        FicheVeille.model_validate({**FICHE_EXEMPLE, "priorite": 9})
    except ValidationError:
        print("Priorité 9 refusée par la validation")


if __name__ == "__main__":
    main()
