"""Contrats déterministes de la leçon 11 (aucun service distant)."""

from decimal import Decimal

import pytest

from lesson_11_evaluation.evaluate import (
    CAS_FICTIFS,
    CasVeille,
    estimer_cout_usd,
    evaluer_cas,
    evaluer_jeu,
)


def test_precision_rappel_et_denominators_explicites():
    rapport = evaluer_cas(
        CasVeille(
            verite={"a": "pertinent", "b": "non_pertinent", "c": "pertinent"},
            predictions=("a", "b"),
        )
    )
    assert (rapport.vrais_positifs, rapport.faux_positifs, rapport.faux_negatifs) == (1, 1, 1)
    assert (rapport.denominateur_precision, rapport.denominateur_rappel) == (2, 2)
    assert (rapport.precision, rapport.rappel) == (0.5, 0.5)


def test_predictions_vides_et_aucun_positif():
    rapport = evaluer_cas(CasVeille(verite={"a": "pertinent"}, predictions=()))
    assert (rapport.precision, rapport.rappel) == (0.0, 0.0)
    assert (rapport.denominateur_precision, rapport.denominateur_rappel) == (0, 1)
    aucun_positif = evaluer_cas(CasVeille(verite={"a": "non_pertinent"}, predictions=()))
    assert (aucun_positif.precision, aucun_positif.rappel) == (0.0, 0.0)
    assert (aucun_positif.denominateur_precision, aucun_positif.denominateur_rappel) == (0, 0)


def test_label_de_verite_invalide_rejete():
    with pytest.raises(ValueError, match="label de vérité invalide"):
        evaluer_cas(CasVeille(verite={"article-secret": "peut-être"}, predictions=()))


def test_predictions_inconnues_comptent_comme_faux_positifs_et_doublons_rejetes():
    rapport = evaluer_cas(CasVeille(verite={"a": "pertinent"}, predictions=("inconnu",)))
    assert (rapport.vrais_positifs, rapport.faux_positifs, rapport.faux_negatifs) == (0, 1, 1)
    with pytest.raises(ValueError, match="doublons"):
        evaluer_cas(CasVeille(verite={"a": "pertinent"}, predictions=("a", "a")))


def test_traces_ne_contiennent_pas_le_contenu_des_cas():
    rapport = evaluer_cas(
        CasVeille(verite={"identifiant-prive-123": "pertinent"}, predictions=("identifiant-prive-123",))
    )
    assert [etape.etape for etape in rapport.traces] == ["validation", "comparaison"]
    assert "identifiant-prive-123" not in repr(rapport.traces)
    assert all(isinstance(etape.nombre, int) for etape in rapport.traces)


def test_estimation_fictive_decimal_et_validation():
    assert estimer_cout_usd(1250, 500) == Decimal("0.003250")
    assert estimer_cout_usd(1, 0) == Decimal("0.000001")
    with pytest.raises(ValueError, match="entiers positifs ou nuls"):
        estimer_cout_usd(-1, 0)
    with pytest.raises(ValueError, match="entiers positifs ou nuls"):
        estimer_cout_usd(True, 0)


def test_jeu_fictif_reproductible():
    rapports = evaluer_jeu(CAS_FICTIFS)
    assert len(rapports) == 3
    assert [(r.precision, r.rappel) for r in rapports] == [(0.5, 0.5), (1.0, 1.0), (0.0, 0.0)]
