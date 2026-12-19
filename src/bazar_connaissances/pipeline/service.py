"""Service Cloud Run de l'ingestion : corpus du bucket, vrai Gemini, Qdrant Cloud."""

import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI
from google import genai
from google.cloud import storage
from qdrant_client import QdrantClient

from bazar_connaissances.commun.vectorisation import VectoriseurGemini
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant
from bazar_connaissances.pipeline.ingestion import Ingestion
from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.source import SourceBucket
from bazar_connaissances.pipeline.metadonnees.exceptions import lire_documents_perimes

EXCEPTIONS = Path("exceptions.toml")
DELAI_QDRANT_SECONDES = 60

app = FastAPI()


def creer_ingestion() -> Ingestion:
    projet = os.environ["PROJET_GCP"]
    bucket = storage.Client(project=projet).bucket(os.environ["BUCKET_CORPUS"])
    gemini = genai.Client(vertexai=True, project=projet, location="europe-west1")
    qdrant = QdrantClient(
        url=os.environ["QDRANT_URL"],
        api_key=os.environ["QDRANT_API_KEY"],
        timeout=DELAI_QDRANT_SECONDES,
    )
    return Ingestion(
        SourceBucket(bucket), LecteurDocling(), VectoriseurGemini(gemini), IndexQdrant(qdrant)
    )


@app.post("/ingestions")
def lancer_ingestion(ingestion: Annotated[Ingestion, Depends(creer_ingestion)]) -> dict:
    """Construit une nouvelle version de l'index, sans toucher aux précédentes."""
    version = f"politique_{datetime.now(UTC):%Y%m%d_%H%M%S}"
    corpus = ingestion.construire_index(version, lire_documents_perimes(EXCEPTIONS))
    return {
        "version": version,
        "morceaux": len(corpus.morceaux),
        "ignores": corpus.ignores,
        "rejets": corpus.rejets,
    }
