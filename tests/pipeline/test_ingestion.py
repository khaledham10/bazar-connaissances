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

LIVRAISON = [1.0, 0.0] + [0.0] * (DIMENSIONS - 2)
RETOURS = [0.0, 1.0] + [0.0] * (DIMENSIONS - 2)


class SourceEnMemoire:
    def lire_fichiers(self):
        for nom in ("livraison", "casse", "ancienne", "retours"):
            yield FichierSource(f"public/faq/{nom}.html", b"")


class LecteurSimule:
    def lire(self, fichier):
        if "casse" in fichier.chemin:
            raise LectureImpossible("document vide")
        titre = "Livraison" if "livraison" in fichier.chemin else "Retours"
        return DocumentLu(fichier.chemin, titre, (Texte("En vigueur le 01/11/2026"),))


class VectoriseurSimule:
    """Remplace Gemini : un vecteur différent pour chaque sujet."""

    def vectoriser_documents(self, textes):
        return [LIVRAISON if "Livraison" in texte else RETOURS for texte in textes]


def test_construire_index_donne_a_chaque_morceau_son_vecteur_et_rend_ce_qui_est_ecarte():
    client = QdrantClient(":memory:")
    ingestion = Ingestion(
        SourceEnMemoire(), LecteurSimule(), VectoriseurSimule(), IndexQdrant(client)
    )

    corpus = ingestion.construire_index("politique_8", frozenset({"public/faq/ancienne.html"}))

    points, _ = client.scroll("politique_8", with_vectors=True)
    assert {point.payload["identifiant"]: point.vector["dense"] for point in points} == {
        "livraison@faq-livraison": LIVRAISON,
        "retours@faq-retours": RETOURS,
    }
    assert corpus.rejets == (Rejet("public/faq/casse.html", "document vide"),)
    assert corpus.ignores == ("public/faq/ancienne.html",)
