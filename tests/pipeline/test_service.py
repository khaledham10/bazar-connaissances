import re

from fastapi.testclient import TestClient

from bazar_connaissances.pipeline.ingestion import Ingestion
from bazar_connaissances.pipeline.lecture.modeles import Rejet
from bazar_connaissances.pipeline.lecture.source import SourceBucket
from bazar_connaissances.pipeline.modeles import CorpusPret
from bazar_connaissances.pipeline.service import app, creer_ingestion


class IngestionSimulee:
    def construire_index(self, nom, perimes):
        self.nom = nom
        self.perimes = perimes
        return CorpusPret(
            morceaux=(),
            rejets=(Rejet("public/faq/casse.html", "document vide"),),
            ignores=("public/faq/faq-v1.html",),
        )


def test_post_ingestions_construit_une_version_datee_et_rend_ce_qui_est_ecarte(monkeypatch):
    ingestion = IngestionSimulee()
    monkeypatch.setitem(app.dependency_overrides, creer_ingestion, lambda: ingestion)

    reponse = TestClient(app).post("/ingestions")

    assert reponse.status_code == 200
    assert re.fullmatch(r"politique_\d{8}_\d{6}", ingestion.nom)
    assert "public/faq/faq-v1.html" in ingestion.perimes
    assert reponse.json() == {
        "version": ingestion.nom,
        "morceaux": 0,
        "ignores": ["public/faq/faq-v1.html"],
        "rejets": [{"chemin": "public/faq/casse.html", "raison": "document vide"}],
    }


def test_creer_ingestion_se_branche_sur_le_bucket_et_le_qdrant_configures(monkeypatch):
    appels = {}
    module = "bazar_connaissances.pipeline.service"

    class StockageSimule:
        def __init__(self, project):
            appels["projet"] = project

        def bucket(self, nom):
            appels["bucket"] = nom
            return object()

    monkeypatch.setattr(f"{module}.storage.Client", StockageSimule)
    monkeypatch.setattr(f"{module}.genai.Client", lambda **options: object())
    monkeypatch.setattr(f"{module}.QdrantClient", lambda **options: appels.update(options))
    monkeypatch.setenv("PROJET_GCP", "projet-test")
    monkeypatch.setenv("BUCKET_CORPUS", "corpus-test")
    monkeypatch.setenv("QDRANT_URL", "https://qdrant.test")
    monkeypatch.setenv("QDRANT_API_KEY", "fausse-cle")

    ingestion = creer_ingestion()

    assert isinstance(ingestion, Ingestion)
    assert isinstance(ingestion._source, SourceBucket)
    assert appels["projet"] == "projet-test"
    assert appels["bucket"] == "corpus-test"
    assert (appels["url"], appels["api_key"]) == ("https://qdrant.test", "fausse-cle")
