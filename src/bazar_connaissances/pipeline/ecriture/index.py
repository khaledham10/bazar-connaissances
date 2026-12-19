"""Écrit dans Qdrant une version complète de l'index."""

from collections.abc import Sequence

from qdrant_client import QdrantClient
from qdrant_client.models import (
    CreateAlias,
    CreateAliasOperation,
    DeleteAlias,
    DeleteAliasOperation,
    Distance,
    PayloadSchemaType,
    PointStruct,
    VectorParams,
)

from bazar_connaissances.commun.reglages import ALIAS_COURANT, DIMENSIONS, VECTEUR_DENSE

CHAMPS_FILTRES = ("valide_du", "valide_au")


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
        # Qdrant Cloud peut refuser de filtrer sur un champ qui n'est pas indexé.
        for champ in CHAMPS_FILTRES:
            self._client.create_payload_index(nom, champ, PayloadSchemaType.DATETIME, wait=True)
        self._client.upsert(nom, list(points), wait=True)

    def activer_version(self, nom: str) -> None:
        """Déplace l'alias en une seule opération : les agents ne voient jamais d'entre-deux."""
        self._client.update_collection_aliases(
            [
                DeleteAliasOperation(delete_alias=DeleteAlias(alias_name=ALIAS_COURANT)),
                CreateAliasOperation(
                    create_alias=CreateAlias(collection_name=nom, alias_name=ALIAS_COURANT)
                ),
            ]
        )
