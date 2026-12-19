from datetime import date

import pytest

from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.lecture.modeles import (
    DocumentLu,
    FichierSource,
    LectureImpossible,
    LigneTableau,
    Rejet,
    Texte,
    Titre,
)
from bazar_connaissances.pipeline.metadonnees.modeles import MetadonneesIncompletes, Periode
from bazar_connaissances.pipeline.modeles import MorceauPret
from bazar_connaissances.pipeline.preparation import preparer_corpus, preparer_morceaux


def test_chaque_morceau_herite_des_metadonnees_de_son_document():
    document = DocumentLu(
        "public/cgv/retours-v2.html",
        "Retours",
        (
            Texte("En vigueur à compter du 1er novembre 2026"),
            Titre("RET-1"),
            Texte("Annulation gratuite."),
        ),
    )

    prets = preparer_morceaux(document)

    periode = Periode(date(2026, 11, 1))
    assert len(prets) == 2
    assert prets[1] == MorceauPret(
        Morceau("RET-1@cgv-retours-v2", "Retours › RET-1", "Annulation gratuite."),
        "public/cgv/retours-v2.html",
        "publique",
        1,
        periode,
    )
    assert prets[0].periode == periode


def test_chaque_ligne_d_une_grille_garde_sa_propre_periode():
    lignes = (
        LigneTableau({"plafond": "2", "valide_du": "2026-01-01", "valide_au": "2026-10-31"}),
        LigneTableau({"plafond": "5", "valide_du": "2026-11-01", "valide_au": ""}),
    )

    prets = preparer_morceaux(DocumentLu("interne/grilles/gestes.csv", "Gestes", lignes))

    assert [(pret.morceau.contenu.splitlines()[0], pret.periode) for pret in prets] == [
        ("plafond : 2", Periode(date(2026, 1, 1), date(2026, 10, 31))),
        ("plafond : 5", Periode(date(2026, 11, 1))),
    ]


def test_un_document_sans_date_est_refuse():
    document = DocumentLu("public/cgv/retours.html", "Retours", (Texte("Bonjour."),))

    with pytest.raises(MetadonneesIncompletes, match="période d'effet absente"):
        preparer_morceaux(document)


class SourceEnMemoire:
    """Remplace le bucket : trois fichiers, sans contenu."""

    def lire_fichiers(self):
        for nom in ("ancienne", "casse", "retours"):
            yield FichierSource(f"public/faq/{nom}.html", b"")


class LecteurSimule:
    """Remplace Docling : lit tout, sauf le fichier « casse », qui lève l'erreur choisie."""

    def __init__(self, erreur):
        self._erreur = erreur
        self.lus = []

    def lire(self, fichier):
        self.lus.append(fichier.chemin)
        if "casse" in fichier.chemin:
            raise self._erreur
        return DocumentLu(fichier.chemin, "Retours", (Texte("En vigueur le 01/11/2026"),))


PERIMES = frozenset({"public/faq/ancienne.html"})


@pytest.mark.parametrize(
    "erreur", [LectureImpossible("document vide"), MetadonneesIncompletes("document vide")]
)
def test_preparer_corpus_rejette_un_fichier_en_erreur_et_continue(erreur):
    corpus = preparer_corpus(SourceEnMemoire(), LecteurSimule(erreur), PERIMES)

    assert [pret.chemin for pret in corpus.morceaux] == ["public/faq/retours.html"]
    assert corpus.rejets == (Rejet("public/faq/casse.html", "document vide"),)


def test_preparer_corpus_ignore_un_document_perime_sans_le_lire():
    lecteur = LecteurSimule(LectureImpossible("document vide"))

    corpus = preparer_corpus(SourceEnMemoire(), lecteur, PERIMES)

    assert corpus.ignores == ("public/faq/ancienne.html",)
    assert lecteur.lus == ["public/faq/casse.html", "public/faq/retours.html"]


def test_preparer_corpus_s_arrete_sur_un_bug():
    with pytest.raises(ZeroDivisionError):
        preparer_corpus(SourceEnMemoire(), LecteurSimule(ZeroDivisionError()), PERIMES)
