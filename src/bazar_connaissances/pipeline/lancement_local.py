"""Lance toute l'ingestion sur ce poste : corpus du dépôt, vrai Gemini, index sur le disque."""

import os
from pathlib import Path

from google import genai
from qdrant_client import QdrantClient

from bazar_connaissances.commun.vectorisation import VectoriseurGemini
from bazar_connaissances.pipeline.ecriture.index import IndexQdrant
from bazar_connaissances.pipeline.ingestion import Ingestion
from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.source import SourceDossier
from bazar_connaissances.pipeline.metadonnees.exceptions import lire_documents_perimes

CORPUS = Path("corpus")
EXCEPTIONS = Path("exceptions.toml")
DOSSIER_INDEX = "index"
VERSION = "politique_local"


def main() -> None:
    gemini = genai.Client(vertexai=True, project=os.environ["PROJET_GCP"], location="europe-west1")
    qdrant = QdrantClient(path=DOSSIER_INDEX)
    ingestion = Ingestion(
        SourceDossier(CORPUS), LecteurDocling(), VectoriseurGemini(gemini), IndexQdrant(qdrant)
    )
    corpus = ingestion.construire_index(VERSION, lire_documents_perimes(EXCEPTIONS))
    qdrant.close()

    print(f"{len(corpus.morceaux)} morceaux rangés dans {DOSSIER_INDEX}/")
    print(f"Ignorés : {list(corpus.ignores)}")
    print(f"Rejetés : {[f'{rejet.chemin} ({rejet.raison})' for rejet in corpus.rejets]}")


if __name__ == "__main__":
    main()
