from datetime import date

import pytest
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

from bazar_connaissances.commun.modeles import Passage
from bazar_connaissances.commun.recherche import RecherchePolitique
from bazar_connaissances.commun.reglages import DIMENSIONS
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant


def vecteur(x: float, y: float) -> list[float]:
    return [x, y] + [0.0] * (DIMENSIONS - 2)


def point(id, identifiant, dense, valide_du, valide_au):
    return PointStruct(
        id=id,
        vector={"dense": dense},
        payload={
            "identifiant": identifiant,
            "contexte": "Remboursements",
            "texte": "Remboursements\nSous 5 jours.",
            "chemin": "public/cgv/remboursements.html",
            "page": None,
            "visibilite": "publique",
            "priorite": 1,
            "valide_du": valide_du,
            "valide_au": valide_au,
        },
    )


class VectoriseurSimule:
    def vectoriser_question(self, question):
        return tuple(vecteur(1, 0))


class ReclasseurSimule:
    """Retient ce qu'il reçoit, et inverse l'ordre si on le lui demande."""

    def __init__(self):
        self.inverse = False

    def reclasser(self, question, passages):
        self.recus = passages
        return list(reversed(passages)) if self.inverse else list(passages)


@pytest.fixture
def reclasseur():
    return ReclasseurSimule()


@pytest.fixture
def recherche(reclasseur):
    client = QdrantClient(":memory:")
    IndexQdrant(client).creer_version(
        "politique_1",
        [
            point(1, "REM-4@v1", vecteur(1, 0), "2026-01-01", "2026-10-31"),
            point(2, "REM-4@v2", vecteur(1, 0), "2026-11-01", None),
            point(3, "LIV-1", vecteur(0, 1), "2026-01-01", None),
        ],
    )
    return RecherchePolitique(client, VectoriseurSimule(), reclasseur, "politique_1")


@pytest.mark.parametrize(
    ("jour", "attendus"),
    [
        (date(2025, 12, 31), []),
        (date(2026, 1, 1), ["REM-4@v1", "LIV-1"]),
        (date(2026, 10, 31), ["REM-4@v1", "LIV-1"]),
        (date(2026, 11, 1), ["REM-4@v2", "LIV-1"]),
    ],
)
def test_seules_les_regles_en_vigueur_sortent_de_la_plus_proche_a_la_plus_eloignee(
    recherche, jour, attendus
):
    passages = recherche.chercher("remboursée quand ?", jour)

    assert [passage.identifiant for passage in passages] == attendus


def test_k_limite_le_nombre_de_passages(recherche):
    assert len(recherche.chercher("remboursée quand ?", date(2026, 3, 1), k=1)) == 1


def test_les_candidats_sont_reclasses_avant_d_etre_limites_a_k(recherche, reclasseur):
    reclasseur.inverse = True

    passages = recherche.chercher("remboursée quand ?", date(2026, 3, 1), k=1)

    assert len(reclasseur.recus) == 2
    assert [passage.identifiant for passage in passages] == ["LIV-1"]


def test_un_passage_porte_de_quoi_etre_cite(recherche):
    passage = recherche.chercher("remboursée quand ?", date(2026, 3, 1))[0]

    assert passage == Passage(
        identifiant="REM-4@v1",
        contexte="Remboursements",
        texte="Remboursements\nSous 5 jours.",
        chemin="public/cgv/remboursements.html",
        page=None,
        visibilite="publique",
        priorite=1,
        valide_du=date(2026, 1, 1),
        valide_au=date(2026, 10, 31),
        score=pytest.approx(1.0),
    )
