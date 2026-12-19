from datetime import date

import pytest

from bazar_connaissances.pipeline.lecture.modeles import DocumentLu, LigneTableau, Texte, Titre
from bazar_connaissances.pipeline.metadonnees.modeles import MetadonneesIncompletes, Periode
from bazar_connaissances.pipeline.metadonnees.periodes import lire_periode_de_ligne, trouver_periode


def document(*textes):
    return DocumentLu("x.html", titre="X", blocs=(Titre("X"), *map(Texte, textes)))


@pytest.mark.parametrize(
    ("phrase", "attendue"),
    [
        ("En vigueur à compter du 1er novembre 2026", Periode(date(2026, 11, 1))),
        (
            "En vigueur du 1er janvier 2026 au 31 octobre 2026",
            Periode(date(2026, 1, 1), date(2026, 10, 31)),
        ),
        ("En vigueur à compter du 15 août 2026.", Periode(date(2026, 8, 15))),
    ],
)
def test_trouver_periode_lit_la_phrase_en_vigueur(phrase, attendue):
    assert trouver_periode(document("Bonjour.", phrase)) == attendue


@pytest.mark.parametrize(
    "phrase",
    [
        "EN VIGUEUR À COMPTER DU 1ER NOVEMBRE 2026",
        "en vigueur a partir du 1 novembre 2026",
        "Entrée en vigueur : 01/11/2026",
        "Applicable à partir du 1er novembre 2026",
        "Valable dès le 1er  novembre 2026.",
        "Date d\N{RIGHT SINGLE QUOTATION MARK}effet : 2026-11-01",
        "Prend effet le 1er novembre 2026",
    ],
)
def test_trouver_periode_accepte_d_autres_formulations(phrase):
    assert trouver_periode(document(phrase)) == Periode(date(2026, 11, 1))


@pytest.mark.parametrize(
    "phrase",
    [
        "Valable du 01/01/2026 au 31/10/2026",
        "Applicable du 1er janvier 2026 jusqu'au 31 octobre 2026",
        "En vigueur à compter du 1er janvier 2026, jusqu'au 31 octobre 2026",
    ],
)
def test_trouver_periode_accepte_d_autres_formulations_avec_une_fin(phrase):
    assert trouver_periode(document(phrase)) == Periode(date(2026, 1, 1), date(2026, 10, 31))


def test_trouver_periode_ignore_une_phrase_du_texte_qui_y_ressemble():
    textes = ["Applicable le 2 mars 2026", "Valable uniquement pour un article non ouvert."]

    assert trouver_periode(document(*textes)) == Periode(date(2026, 3, 2))


def test_trouver_periode_accepte_une_phrase_repetee():
    phrase = "En vigueur à compter du 1er janvier 2026"

    assert trouver_periode(document(phrase, "Sommaire", phrase)) == Periode(date(2026, 1, 1))


@pytest.mark.parametrize(
    ("textes", "raison"),
    [
        pytest.param(["Bonjour."], "absente", id="absente"),
        pytest.param(
            ["En vigueur à compter du 31 février 2026"], "illisible", id="jour impossible"
        ),
        pytest.param(["En vigueur bientôt"], "illisible", id="sans date"),
        pytest.param(["En vigueur du 1er mars 2026"], "illisible", id="fin oubliée"),
        pytest.param(
            ["En vigueur du 2 mars 2026 au 1er mars 2026"], "illisible", id="fin avant le début"
        ),
        pytest.param(
            ["En vigueur à compter du 1er mars 2026", "En vigueur à compter du 2 mars 2026"],
            "plusieurs",
            id="contradictoires",
        ),
    ],
)
def test_trouver_periode_refuse_une_date_manquante_ou_douteuse(textes, raison):
    with pytest.raises(MetadonneesIncompletes, match=raison):
        trouver_periode(document(*textes))


@pytest.mark.parametrize(
    ("debut", "fin", "attendue"),
    [
        ("2026-01-01", "2026-10-31", Periode(date(2026, 1, 1), date(2026, 10, 31))),
        ("2026-11-01", "", Periode(date(2026, 11, 1))),
    ],
)
def test_lire_periode_de_ligne_lit_les_deux_colonnes(debut, fin, attendue):
    ligne = LigneTableau({"motif": "retard", "valide_du": debut, "valide_au": fin})

    assert lire_periode_de_ligne(ligne) == attendue


@pytest.mark.parametrize(
    ("cellules", "raison"),
    [
        pytest.param({"motif": "retard"}, "sans date", id="colonnes absentes"),
        pytest.param({"valide_du": "", "valide_au": "2026-10-31"}, "sans date", id="début vide"),
        pytest.param({"valide_du": "bientôt"}, "illisible", id="pas une date"),
        pytest.param(
            {"valide_du": "2026-01-01", "valide_au": "2026-13-01"}, "illisible", id="mois 13"
        ),
        pytest.param(
            {"valide_du": "2026-11-01", "valide_au": "2026-10-31"}, "illisible", id="fin avant"
        ),
    ],
)
def test_lire_periode_de_ligne_refuse_une_date_manquante_ou_fausse(cellules, raison):
    with pytest.raises(MetadonneesIncompletes, match=raison):
        lire_periode_de_ligne(LigneTableau(cellules))
