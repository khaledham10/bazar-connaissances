"""Construit une version de l'index à partir du corpus, en enchaînant toutes les étapes."""

from bazar_connaissances.commun.vectorisation import VectoriseurGemini
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant
from bazar_connaissances.pipeline.ecriture.points import creer_point
from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.source import SourceCorpus
from bazar_connaissances.pipeline.modeles import CorpusPret
from bazar_connaissances.pipeline.preparation import preparer_corpus


class Ingestion:
    """Reçoit ses outils : un dossier ou un bucket, un Qdrant en mémoire ou dans le cloud."""

    def __init__(
        self,
        source: SourceCorpus,
        lecteur: LecteurDocling,
        vectoriseur: VectoriseurGemini,
        index: IndexQdrant,
    ) -> None:
        self._source = source
        self._lecteur = lecteur
        self._vectoriseur = vectoriseur
        self._index = index

    def construire_index(self, nom: str, perimes: frozenset[str]) -> CorpusPret:
        """Rend le corpus préparé, pour savoir ce qui a été rejeté ou ignoré."""
        corpus = preparer_corpus(self._source, self._lecteur, perimes)
        vecteurs = self._vectoriseur.vectoriser_documents(
            [pret.morceau.texte for pret in corpus.morceaux]
        )
        points = [
            creer_point(pret, vecteur)
            for pret, vecteur in zip(corpus.morceaux, vecteurs, strict=True)
        ]
        self._index.creer_version(nom, points)
        return corpus
