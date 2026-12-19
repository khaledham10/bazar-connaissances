from threading import Event
from types import SimpleNamespace

from google.genai import types

from bazar_connaissances.commun.vectorisation import VectoriseurGemini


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


class ModelesDontLePremierEstLent:
    """Le premier texte n'a sa réponse qu'après le second."""

    def __init__(self):
        self._second_termine = Event()

    def embed_content(self, contents, **_):
        if contents == "premier":
            assert self._second_termine.wait(timeout=5)
        else:
            self._second_termine.set()
        vecteur = [1.0] if contents == "premier" else [2.0]
        return types.EmbedContentResponse(embeddings=[types.ContentEmbedding(values=vecteur)])


def test_vectoriser_documents_garde_l_ordre_des_textes():
    vectoriseur = VectoriseurGemini(SimpleNamespace(models=ModelesDontLePremierEstLent()))

    assert vectoriseur.vectoriser_documents(["premier", "second"]) == [(1.0,), (2.0,)]


def test_vectoriser_question_utilise_le_reglage_des_questions():
    modeles = ModelesSimules()

    vecteur = VectoriseurGemini(SimpleNamespace(models=modeles)).vectoriser_question("Quand ?")

    assert vecteur == (0.1, -0.2)
    assert modeles.appel["contents"] == "Quand ?"
    assert modeles.appel["config"].task_type == "RETRIEVAL_QUERY"
