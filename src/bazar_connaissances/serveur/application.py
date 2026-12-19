"""Service Cloud Run de la recherche : un outil MCP, en lecture seule, pour les agents."""

import os
from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from google import genai
from pydantic import Field
from qdrant_client import QdrantClient
from starlette.applications import Starlette

from bazar_connaissances.commun.modeles import Passage
from bazar_connaissances.commun.recherche import RecherchePolitique
from bazar_connaissances.commun.reclassement import ReclasseurGemini
from bazar_connaissances.commun.reglages import ALIAS_COURANT
from bazar_connaissances.commun.vectorisation import VectoriseurGemini


def creer_serveur(recherche: RecherchePolitique) -> FastMCP:
    serveur = FastMCP("bazar-connaissances")

    @serveur.tool(annotations={"readOnlyHint": True})
    def chercher_politique(
        question: Annotated[str, Field(min_length=1, description="Ce que l'on veut savoir.")],
        date_commande: Annotated[date, Field(description="Elle décide de la version des règles.")],
        k: Annotated[int, Field(ge=1, le=10, description="Nombre de passages.")] = 5,
    ) -> list[Passage]:
        """Trouve dans la politique de Bazar Atlas les passages qui répondent à une question.

        Seules les règles en vigueur à la date de la commande sont renvoyées, la meilleure d'abord.
        Un passage de visibilité « interne » ne doit pas être cité au client.
        """
        return recherche.chercher(question, date_commande, k)

    return serveur


def creer_application() -> Starlette:
    """Appelée par uvicorn au démarrage. Sans session : chaque appel se suffit à lui-même."""
    gemini = genai.Client(vertexai=True, project=os.environ["PROJET_GCP"], location="europe-west1")
    qdrant = QdrantClient(url=os.environ["QDRANT_URL"], api_key=os.environ["QDRANT_API_KEY"])
    recherche = RecherchePolitique(
        qdrant, VectoriseurGemini(gemini), ReclasseurGemini(gemini), ALIAS_COURANT
    )
    return creer_serveur(recherche).http_app(stateless_http=True)
