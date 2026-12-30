"""Le fan-out Send rend un résultat par thème, y compris un échec métier."""

from .flow import agreger, construire_graphe


def test_trois_themes_produisent_trois_resultats_dans_l_ordre_initial() -> None:
    themes = ["python", "agents", "rust"]
    etat = construire_graphe().invoke({"themes": themes})
    assert [r["index"] for r in etat["resultats_tries"]] == [0, 1, 2]
    assert [r["theme"] for r in etat["resultats_tries"]] == themes
    assert len(etat["resultats_tries"]) == len(themes)
    assert [r["statut"] for r in etat["resultats_tries"]] == [
        "ok", "ok", "echec"
    ]
    assert etat["resultats_tries"][2]["detail"] == "Aucune fiche fictive pour rust."


def test_agregation_trie_un_reducteur_dans_un_ordre_arbitraire() -> None:
    etat = construire_graphe().invoke({"themes": ["python", "rust", "agents"]})
    etat["resultats"].reverse()
    assert [r["index"] for r in agreger(etat)["resultats_tries"]] == [0, 1, 2]


def test_agregation_refuse_un_resultat_manquant_ou_duplique() -> None:
    etat = construire_graphe().invoke({"themes": ["python", "agents", "rust"]})
    for resultats_invalides in (etat["resultats"][:-1],
                                 [etat["resultats"][0]] * 3):
        etat["resultats"] = resultats_invalides
        try:
            agreger(etat)
        except AssertionError:
            pass
        else:
            raise AssertionError("Un résultat par entrée est obligatoire")
