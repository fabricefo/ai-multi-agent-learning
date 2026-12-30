"""Contrats du premier graphe de veille, sans modèle ni réseau."""

from .flow import construire_graphe


def test_deux_noeuds_se_succedent_et_conservent_le_theme() -> None:
    graphe = construire_graphe()
    mises_a_jour = list(graphe.stream({"theme": "python"}, stream_mode="updates"))
    assert [next(iter(etape)) for etape in mises_a_jour] == [
        "selectionner_article", "rediger_fiche"
    ]
    assert mises_a_jour[0]["selectionner_article"] == {"titre": "Types en Python"}
    assert mises_a_jour[1]["rediger_fiche"] == {
        "fiche": "À lire : Types en Python (thème : python)."
    }
    assert graphe.invoke({"theme": "python"}) == {
        "theme": "python",
        "titre": "Types en Python",
        "fiche": "À lire : Types en Python (thème : python).",
    }


def test_theme_inconnu_ne_produit_pas_de_fausse_actualite() -> None:
    assert construire_graphe().invoke({"theme": "rust"}) == {
        "theme": "rust", "titre": "", "fiche": "Aucun article pour rust."
    }
