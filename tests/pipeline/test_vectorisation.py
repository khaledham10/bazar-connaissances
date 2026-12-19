from types import SimpleNamespace

from google.genai import types

from bazar_connaissances.pipeline.vectorisation import VectoriseurGemini


class ModelesSimules:
    """Remplace l'API de Gemini : retient l'appel et rend un petit vecteur."""

    def embed_content(self, **appel):
        self.appel = appel
        return types.EmbedContentResponse(embeddings=[types.ContentEmbedding(values=[0.1, -0.2])])


def test_vectoriser_document_envoie_le_texte_sans_le_tronquer():
    modeles = ModelesSimules()

    vecteur = VectoriseurGemini(SimpleNamespace(models=modeles)).vectoriser_document("Bonjour.")

    assert vecteur == (0.1, -0.2)
    assert modeles.appel == {
        "model": "gemini-embedding-001",
        "contents": "Bonjour.",
        "config": types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT", output_dimensionality=768, auto_truncate=False
        ),
    }
