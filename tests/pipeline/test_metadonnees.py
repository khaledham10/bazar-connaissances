from datetime import date

import pytest

from bazar_connaissances.pipeline.lecture.modeles import DocumentLu, LigneTableau, Texte, Titre
from bazar_connaissances.pipeline.metadonnees import (
    Metadonnees,
    MetadonneesIncompletes,
    Origine,
    Periode,
    deduire_metadonnees,
    deduire_origine,
    lire_periode_de_ligne,
    trouver_periode,
)


@pytest.mark.parametrize(
    ("chemin", "attendue"),
    [
        ("public/cgv/retours-v1.html", Origine("publique", 1)),
        ("interne/procedures/article-abime.pdf", Origine("interne", 2)),
        ("interne/grilles/gestes-commerciaux.csv", Origine("interne", 2)),
        ("public/faq/faq-v1.html", Origine("publique", 3)),
    ],
)
def test_deduire_origine_depuis_le_dossier(chemin, attendue):
    assert deduire_origine(chemin) == attendue


@pytest.mark.parametrize(
    "chemin", ["interne/notes/idee.md", "public/cgv/brouillons/x.html", "x.md"]
)
def test_deduire_origine_refuse_un_dossier_inconnu(chemin):
    with pytest.raises(MetadonneesIncompletes, match="dossier inconnu"):
        deduire_origine(chemin)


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


def test_deduire_metadonnees_reunit_l_origine_et_la_periode():
    cgv = DocumentLu(
        "public/cgv/retours-v2.html",
        titre="Retours",
        blocs=(Texte("En vigueur à compter du 1er novembre 2026"),),
    )

    assert deduire_metadonnees(cgv) == Metadonnees("publique", 1, Periode(date(2026, 11, 1)))


def grille(*debuts):
    lignes = tuple(LigneTableau({"geste": "avoir", "valide_du": debut}) for debut in debuts)
    return DocumentLu("interne/grilles/gestes.csv", titre="Gestes", blocs=lignes)


def test_deduire_metadonnees_d_une_grille_laisse_la_periode_aux_lignes():
    assert deduire_metadonnees(grille("2026-01-01", "2026-11-01")) == Metadonnees(
        "interne", 2, periode=None
    )


def test_deduire_metadonnees_refuse_une_grille_dont_une_seule_ligne_est_mal_datee():
    with pytest.raises(MetadonneesIncompletes):
        deduire_metadonnees(grille("2026-01-01", ""))


def test_deduire_metadonnees_refuse_une_grille_qui_contient_du_texte_sans_date():
    note = DocumentLu("interne/grilles/note.md", titre="Note", blocs=(Texte("Avoir de 5 €."),))

    with pytest.raises(MetadonneesIncompletes, match="hors tableau"):
        deduire_metadonnees(note)


def test_deduire_metadonnees_date_un_pdf_a_tableaux_par_sa_phrase():
    procedure = DocumentLu(
        "interne/procedures/suivi.pdf",
        titre="Suivi",
        blocs=(Texte("En vigueur à compter du 1er janvier 2026"), LigneTableau({"Cas": "Émis"})),
    )

    assert deduire_metadonnees(procedure) == Metadonnees("interne", 2, Periode(date(2026, 1, 1)))
