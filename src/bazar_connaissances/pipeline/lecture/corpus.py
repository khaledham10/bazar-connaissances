"""Lit tous les fichiers du corpus, sans s'arrêter à ceux qui posent problème."""

from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.modeles import (
    CorpusLu,
    DocumentLu,
    LectureImpossible,
    Rejet,
)
from bazar_connaissances.pipeline.lecture.source import SourceCorpus


def lire_corpus(source: SourceCorpus, lecteur: LecteurDocling) -> CorpusLu:
    documents: list[DocumentLu] = []
    rejets: list[Rejet] = []
    for fichier in source.lire_fichiers():
        try:
            documents.append(lecteur.lire(fichier))
        except LectureImpossible as erreur:
            rejets.append(Rejet(fichier.chemin, raison=str(erreur)))
    return CorpusLu(tuple(documents), tuple(rejets))
