from datetime import date

import pytest

from bazar_connaissances.pipeline.lecture.modeles import DocumentLu, LigneTableau, Texte
from bazar_connaissances.pipeline.metadonnees.modeles import (
    Metadonnees,
    MetadonneesIncompletes,
    Origine,
    Periode,
)
from bazar_connaissances.pipeline.metadonnees.origines import deduire_metadonnees, deduire_origine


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
