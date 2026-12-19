import pytest
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

from bazar_connaissances.commun.reglages import DIMENSIONS
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant


def vecteur(x: float, y: float) -> list[float]:
    return [x, y] + [0.0] * (DIMENSIONS - 2)


POINTS = [
    PointStruct(id=1, vector={"dense": vecteur(1, 0)}, payload={"identifiant": "REM-4"}),
    PointStruct(id=2, vector={"dense": vecteur(0, 1)}, payload={"identifiant": "LIV-1"}),
]


@pytest.fixture
def client():
    return QdrantClient(":memory:")


def test_les_points_ecrits_se_retrouvent_du_plus_proche_au_plus_eloigne(client):
    IndexQdrant(client).creer_version("politique_1", POINTS)

    trouves = client.query_points("politique_1", query=vecteur(0.2, 0.9), using="dense").points

    assert [point.payload["identifiant"] for point in trouves] == ["LIV-1", "REM-4"]


def test_seule_la_direction_des_vecteurs_compte_pas_leur_longueur(client):
    court_et_aligne = PointStruct(id=1, vector={"dense": vecteur(1, 0)})
    long_et_de_biais = PointStruct(id=2, vector={"dense": vecteur(5, 5)})
    IndexQdrant(client).creer_version("politique_1", [long_et_de_biais, court_et_aligne])

    trouves = client.query_points("politique_1", query=vecteur(1, 0), using="dense").points

    assert [point.id for point in trouves] == [1, 2]


def test_une_version_existante_n_est_jamais_ecrasee(client):
    index = IndexQdrant(client)
    index.creer_version("politique_1", POINTS)

    with pytest.raises(ValueError, match="already exists"):
        index.creer_version("politique_1", [])

    assert client.count("politique_1").count == 2


def test_activer_version_deplace_l_alias_vers_la_nouvelle_version(client):
    index = IndexQdrant(client)
    index.creer_version("politique_1", POINTS[:1])
    index.creer_version("politique_2", POINTS)

    index.activer_version("politique_1")
    assert client.count("politique_courant").count == 1

    index.activer_version("politique_2")
    assert client.count("politique_courant").count == 2
