from qdrant_client import QdrantClient

from bazar_connaissances.commun.reglages import DIMENSIONS
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant
from bazar_connaissances.pipeline.ingestion import Ingestion
from bazar_connaissances.pipeline.lecture.modeles import (
    DocumentLu,
    FichierSource,
    LectureImpossible,
    Rejet,
    Texte,
)


class SourceEnMemoire:
    def lire_fichiers(self):
        for nom in ("livraison", "casse", "ancienne"):
            yield FichierSource(f"public/faq/{nom}.html", b"")


class LecteurSimule:
    def lire(self, fichier):
        if "casse" in fichier.chemin:
            raise LectureImpossible("document vide")
        return DocumentLu(fichier.chemin, "Livraison", (Texte("En vigueur le 01/11/2026"),))


class VectoriseurSimule:
    """Remplace Gemini : le même vecteur pour tous les textes."""

    def vectoriser_documents(self, textes):
        return [(1.0,) * DIMENSIONS for _ in textes]


def test_construire_index_range_le_corpus_et_rend_ce_qui_a_ete_ecarte():
    client = QdrantClient(":memory:")
    ingestion = Ingestion(
        SourceEnMemoire(), LecteurSimule(), VectoriseurSimule(), IndexQdrant(client)
    )

    corpus = ingestion.construire_index("politique_1", frozenset({"public/faq/ancienne.html"}))

    points, _ = client.scroll("politique_1")
    assert [point.payload["identifiant"] for point in points] == ["livraison@faq-livraison"]
    assert corpus.rejets == (Rejet("public/faq/casse.html", "document vide"),)
    assert corpus.ignores == ("public/faq/ancienne.html",)
