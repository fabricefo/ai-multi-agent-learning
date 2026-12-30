"""Évaluation locale, déterministe et sans appel de modèle pour une veille fictive."""

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Mapping


@dataclass(frozen=True)
class CasVeille:
    """Vérité par identifiant : 'pertinent' ou 'non_pertinent'."""

    verite: Mapping[str, str]
    predictions: tuple[str, ...]


@dataclass(frozen=True)
class TraceLocale:
    """Étape et compteur uniquement : aucun titre, texte ni identifiant d'article."""

    etape: str
    nombre: int


@dataclass(frozen=True)
class Rapport:
    vrais_positifs: int
    faux_positifs: int
    faux_negatifs: int
    denominateur_precision: int
    denominateur_rappel: int
    precision: float
    rappel: float
    traces: tuple[TraceLocale, ...]


def evaluer_cas(cas: CasVeille) -> Rapport:
    """Un ID prédit inconnu est un faux positif ; les doublons sont interdits.

    Si un dénominateur est nul, la métrique correspondante vaut zéro.
    Les erreurs et traces ne répètent jamais les identifiants fournis.
    """
    if any(label not in {"pertinent", "non_pertinent"} for label in cas.verite.values()):
        raise ValueError("label de vérité invalide")
    if len(cas.predictions) != len(set(cas.predictions)):
        raise ValueError("doublons dans les prédictions")

    pertinents = {identifiant for identifiant, label in cas.verite.items() if label == "pertinent"}
    selection = set(cas.predictions)
    vp = len(selection & pertinents)
    fp = len(selection - pertinents)
    fn = len(pertinents - selection)
    d_precision = vp + fp
    d_rappel = vp + fn
    return Rapport(
        vrais_positifs=vp,
        faux_positifs=fp,
        faux_negatifs=fn,
        denominateur_precision=d_precision,
        denominateur_rappel=d_rappel,
        precision=vp / d_precision if d_precision else 0.0,
        rappel=vp / d_rappel if d_rappel else 0.0,
        traces=(TraceLocale("validation", len(cas.verite)), TraceLocale("comparaison", len(selection))),
    )


def evaluer_jeu(cas: tuple[CasVeille, ...]) -> tuple[Rapport, ...]:
    """Évalue chaque cas, sans média, réseau ni état global."""
    return tuple(evaluer_cas(item) for item in cas)


# Tarif inventé pour l'exercice, en USD / million de jetons ; PAS une facture fournisseur.
TARIF_ENTREE_FICTIF = Decimal("1.00")
TARIF_SORTIE_FICTIF = Decimal("4.00")


def estimer_cout_usd(jetons_entree: int, jetons_sortie: int) -> Decimal:
    """Estimation pédagogique au million de jetons, arrondie au micro-dollar."""
    if any(type(n) is not int or n < 0 for n in (jetons_entree, jetons_sortie)):
        raise ValueError("les jetons doivent être des entiers positifs ou nuls")
    montant = (
        Decimal(jetons_entree) * TARIF_ENTREE_FICTIF
        + Decimal(jetons_sortie) * TARIF_SORTIE_FICTIF
    ) / Decimal(1_000_000)
    return montant.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)


CAS_FICTIFS = (
    CasVeille(
        verite={"python-types": "pertinent", "pub-python": "non_pertinent", "python-tests": "pertinent"},
        predictions=("python-types", "pub-python"),
    ),
    CasVeille(verite={"rust-outils": "pertinent", "pub-rust": "non_pertinent"}, predictions=("rust-outils",)),
    CasVeille(verite={"securite-guide": "pertinent"}, predictions=()),
)


def main() -> None:
    for index, rapport in enumerate(evaluer_jeu(CAS_FICTIFS), start=1):
        print(
            f"Cas {index} : précision={rapport.precision:.2f} "
            f"({rapport.vrais_positifs}/{rapport.denominateur_precision}), "
            f"rappel={rapport.rappel:.2f} "
            f"({rapport.vrais_positifs}/{rapport.denominateur_rappel}), "
            f"traces={rapport.traces}"
        )
    print(
        "Coût illustratif (non facturé) : "
        f"{estimer_cout_usd(1250, 500)} USD "
        "pour 1 250 jetons d'entrée et 500 de sortie "
        "(tarifs fictifs : 1,00 / 4,00 USD par million)."
    )


if __name__ == "__main__":
    main()
