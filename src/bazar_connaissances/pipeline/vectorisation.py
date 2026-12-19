"""Transforme un texte en vecteur : des nombres qui représentent son sens."""

from google import genai
from google.genai import types

MODELE = "gemini-embedding-001"
DIMENSIONS = 768


class VectoriseurGemini:
    """Seul endroit du pipeline qui connaît le modèle d'embedding."""

    def __init__(self, client: genai.Client) -> None:
        self._client = client

    def vectoriser_document(self, texte: str) -> tuple[float, ...]:
        """Un texte trop long lève une erreur : par défaut, sa fin serait coupée sans prévenir."""
        reponse = self._client.models.embed_content(
            model=MODELE,
            contents=texte,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=DIMENSIONS,
                auto_truncate=False,
            ),
        )
        return tuple(reponse.embeddings[0].values)
