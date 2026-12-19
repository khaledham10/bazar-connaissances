"""Transforme un texte en vecteur : des nombres qui représentent son sens."""

from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor

from google import genai
from google.genai import types

from bazar_connaissances.commun.reglages import APPELS_SIMULTANES, DIMENSIONS, MODELE_EMBEDDING


class VectoriseurGemini:
    """Seul endroit du projet qui connaît le modèle d'embedding."""

    def __init__(self, client: genai.Client) -> None:
        self._client = client

    def vectoriser_documents(self, textes: Sequence[str]) -> list[tuple[float, ...]]:
        """Un appel par texte, limite du modèle. Les vecteurs suivent l'ordre des textes."""
        with ThreadPoolExecutor(APPELS_SIMULTANES) as executeur:
            return list(executeur.map(self.vectoriser_document, textes))

    def vectoriser_document(self, texte: str) -> tuple[float, ...]:
        return self._vectoriser(texte, usage="RETRIEVAL_DOCUMENT")

    def vectoriser_question(self, question: str) -> tuple[float, ...]:
        """Même modèle que les documents, avec le réglage prévu pour les questions."""
        return self._vectoriser(question, usage="RETRIEVAL_QUERY")

    def _vectoriser(self, texte: str, usage: str) -> tuple[float, ...]:
        """Un texte trop long lève une erreur : par défaut, sa fin serait coupée sans prévenir."""
        reponse = self._client.models.embed_content(
            model=MODELE_EMBEDDING,
            contents=texte,
            config=types.EmbedContentConfig(
                task_type=usage,
                output_dimensionality=DIMENSIONS,
                auto_truncate=False,
            ),
        )
        return tuple(reponse.embeddings[0].values)
