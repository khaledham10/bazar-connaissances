"""Service Cloud Run de l'ingestion : corpus du bucket, vrai Gemini, Qdrant Cloud."""

import os
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI
from google import genai
from google.cloud import storage
from qdrant_client import QdrantClient

from bazar_connaissances.commun.recherche import RecherchePolitique
from bazar_connaissances.commun.reclassement import ReclasseurGemini
from bazar_connaissances.commun.vectorisation import VectoriseurGemini
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant
from bazar_connaissances.pipeline.evaluation.evaluateur import evaluer_recherche
from bazar_connaissances.pipeline.evaluation.questions import lire_questions
from bazar_connaissances.pipeline.evaluation.rapports import RapportsBucket
from bazar_connaissances.pipeline.ingestion import Ingestion
from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.source import SourceBucket, SourceCorpus
from bazar_connaissances.pipeline.metadonnees.exceptions import lire_documents_perimes

EXCEPTIONS = Path("exceptions.toml")
QUESTIONS = Path("eval/questions.toml")
DELAI_QDRANT_SECONDES = 60

app = FastAPI()


@dataclass(frozen=True)
class Outils:
    """Ce dont une ingestion a besoin à l'extérieur du programme."""

    source: SourceCorpus
    lecteur: LecteurDocling
    vectoriseur: VectoriseurGemini
    reclasseur: ReclasseurGemini
    qdrant: QdrantClient
    rapports: RapportsBucket


def creer_outils() -> Outils:
    projet = os.environ["PROJET_GCP"]
    stockage = storage.Client(project=projet)
    gemini = genai.Client(vertexai=True, project=projet, location="europe-west1")
    return Outils(
        source=SourceBucket(stockage.bucket(os.environ["BUCKET_CORPUS"])),
        lecteur=LecteurDocling(),
        vectoriseur=VectoriseurGemini(gemini),
        reclasseur=ReclasseurGemini(gemini),
        qdrant=QdrantClient(
            url=os.environ["QDRANT_URL"],
            api_key=os.environ["QDRANT_API_KEY"],
            timeout=DELAI_QDRANT_SECONDES,
        ),
        rapports=RapportsBucket(stockage.bucket(os.environ["BUCKET_EVALUATION"])),
    )


@app.post("/ingestions")
def lancer_ingestion(outils: Annotated[Outils, Depends(creer_outils)]) -> dict:
    """Construit une version, l'évalue, et ne la met en service que si elle réussit."""
    version = f"politique_{datetime.now(UTC):%Y%m%d_%H%M%S}"
    perimes = lire_documents_perimes(EXCEPTIONS)
    questions = lire_questions(QUESTIONS)
    index = IndexQdrant(outils.qdrant)

    ingestion = Ingestion(outils.source, outils.lecteur, outils.vectoriseur, index)
    corpus = ingestion.construire_index(version, perimes)

    recherche = RecherchePolitique(outils.qdrant, outils.vectoriseur, outils.reclasseur, version)
    evaluation = evaluer_recherche(recherche, questions)
    rapport = outils.rapports.enregistrer(version, evaluation)
    if evaluation.est_reussie:
        index.activer_version(version)

    return {
        "version": version,
        "morceaux": len(corpus.morceaux),
        "ignores": corpus.ignores,
        "rejets": corpus.rejets,
        "notes": asdict(evaluation.notes),
        "mise_en_service": evaluation.est_reussie,
        "rapport": rapport,
    }
