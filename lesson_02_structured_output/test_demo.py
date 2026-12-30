"""Vérification de la forme et des contraintes, indépendamment du réseau."""

import pytest
from pydantic import ValidationError

from lesson_02_structured_output.demo import FICHE_EXEMPLE, FicheVeille, creer_agent


def test_sortie_structuree_hors_ligne() -> None:
    fiche = creer_agent().run_sync("Prépare une fiche").output
    assert isinstance(fiche, FicheVeille)
    assert fiche.model_dump() == FICHE_EXEMPLE


@pytest.mark.parametrize("modification", [{"priorite": 0}, {"priorite": 6}, {"priorite": "3"}, {"titre": ""}, {"autre": "inattendu"}])
def test_donnees_invalides_refusees(modification: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        FicheVeille.model_validate({**FICHE_EXEMPLE, **modification})


def test_champ_obligatoire() -> None:
    sans_source = {cle: valeur for cle, valeur in FICHE_EXEMPLE.items() if cle != "source"}
    with pytest.raises(ValidationError):
        FicheVeille.model_validate(sans_source)
