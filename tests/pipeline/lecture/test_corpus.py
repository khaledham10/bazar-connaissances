import pytest

from bazar_connaissances.pipeline.lecture.corpus import lire_corpus
from bazar_connaissances.pipeline.lecture.modeles import (
    CorpusLu,
    DocumentLu,
    FichierSource,
    LectureImpossible,
    Rejet,
)


class SourceEnMemoire:
    def lire_fichiers(self):
        yield FichierSource("abime.html", b"")
        yield FichierSource("bon.html", b"")


class LecteurQuiRate:
    """Rate toujours « abime.html », avec l'erreur choisie."""

    def __init__(self, erreur):
        self._erreur = erreur

    def lire(self, fichier):
        if fichier.chemin == "abime.html":
            raise self._erreur
        return DocumentLu(fichier.chemin, titre="Bon", blocs=())


def test_lire_corpus_continue_apres_un_fichier_illisible():
    corpus = lire_corpus(SourceEnMemoire(), LecteurQuiRate(LectureImpossible("document vide")))

    assert corpus == CorpusLu(
        documents=(DocumentLu("bon.html", titre="Bon", blocs=()),),
        rejets=(Rejet("abime.html", raison="document vide"),),
    )


def test_lire_corpus_s_arrete_sur_un_bug():
    with pytest.raises(ZeroDivisionError):
        lire_corpus(SourceEnMemoire(), LecteurQuiRate(ZeroDivisionError()))
