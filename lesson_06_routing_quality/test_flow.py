"""Contrats du routage et du contrôle qualité sur les deux branches."""

import pytest
from .flow import construire_graphe, controler_qualite


def test_article_pertinent_passe_par_fiche_puis_controle() -> None:
    graphe = construire_graphe()
    mises_a_jour = list(graphe.stream(
        {"theme": "python", "titre": "Types en Python"}, stream_mode="updates"
    ))
    assert [next(iter(etape)) for etape in mises_a_jour] == [
        "evaluer_pertinence", "rediger_fiche", "controler_qualite"
    ]
    assert graphe.invoke({"theme": "python", "titre": "Types en Python"}) == {
        "theme": "python", "titre": "Types en Python", "pertinent": True,
        "fiche": "À lire : Types en Python.", "decision": "retenu", "qualite_ok": True,
    }


def test_article_hors_sujet_passe_par_rejet_puis_controle() -> None:
    graphe = construire_graphe()
    mises_a_jour = list(graphe.stream(
        {"theme": "python", "titre": "Rust pour débutants"}, stream_mode="updates"
    ))
    assert [next(iter(etape)) for etape in mises_a_jour] == [
        "evaluer_pertinence", "ignorer_article", "controler_qualite"
    ]
    assert graphe.invoke({"theme": "python", "titre": "Rust pour débutants"}) == {
        "theme": "python", "titre": "Rust pour débutants", "pertinent": False,
        "fiche": "", "decision": "écarté", "qualite_ok": True,
    }


def test_controle_signale_une_fiche_vide_pour_article_pertinent() -> None:
    assert controler_qualite({
        "theme": "python", "titre": "Types en Python", "pertinent": True,
        "fiche": "", "decision": "retenu",
    }) == {"qualite_ok": False}

@pytest.mark.parametrize("titre", ["Python: types avancés", "(Python) pour débutants", "Python, Rust et sécurité"])
def test_theme_entier_avec_ponctuation(titre: str) -> None:
    resultat = construire_graphe().invoke({"theme": "python", "titre": titre})
    assert resultat["pertinent"] is True
    assert resultat["decision"] == "retenu"

@pytest.mark.parametrize("titre", ["Pythonique et Rust", "Python3 pour débutants"])
def test_theme_inclus_dans_un_autre_mot_est_ecarte(titre: str) -> None:
    resultat = construire_graphe().invoke({"theme": "python", "titre": titre})
    assert resultat["pertinent"] is False
    assert resultat["decision"] == "écarté"
