"""Écrit dans Qdrant une version complète de l'index."""

from collections.abc import Sequence

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from bazar_connaissances.commun.reglages import DIMENSIONS, VECTEUR_DENSE


class IndexQdrant:
    """Versions de l'index, une collection Qdrant pour chacune."""

    def __init__(self, client: QdrantClient) -> None:
        self._client = client

    def creer_version(self, nom: str, points: Sequence[PointStruct]) -> None:
        """Échoue si la version existe déjà : on n'en écrase jamais une."""
        self._client.create_collection(
            nom,
            vectors_config={VECTEUR_DENSE: VectorParams(size=DIMENSIONS, distance=Distance.COSINE)},
        )
        self._client.upsert(nom, list(points), wait=True)
