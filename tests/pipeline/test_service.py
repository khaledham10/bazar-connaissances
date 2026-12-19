import re

import pytest
from fastapi.testclient import TestClient
from qdrant_client import QdrantClient

from bazar_connaissances.commun.reglages import DIMENSIONS
from bazar_connaissances.pipeline import service
from bazar_connaissances.pipeline.lecture.modeles import (
    DocumentLu,
    FichierSource,
    LectureImpossible,
    Texte,
)
from bazar_connaissances.pipeline.lecture.source import SourceBucket


class SourceEnMemoire:
    def lire_fichiers(self):
        for nom in ("livraison", "casse", "faq-v1"):
            yield FichierSource(f"public/faq/{nom}.html", b"")


class LecteurSimule:
    def lire(self, fichier):
        if "casse" in fichier.chemin:
            raise LectureImpossible("document vide")
        return DocumentLu(fichier.chemin, "Livraison", (Texte("En vigueur le 01/01/2026"),))


class VectoriseurSimule:
    def vectoriser_documents(self, textes):
        return [self.vectoriser_question(texte) for texte in textes]

    def vectoriser_question(self, question):
        return (1.0,) + (0.0,) * (DIMENSIONS - 1)


class ReclasseurSimule:
    def reclasser(self, question, passages):
        return list(passages)


class RapportsSimules:
    def enregistrer(self, version, evaluation):
        self.version = version
        return f"gs://evaluation/rapports/{version}.json"


@pytest.fixture
def outils(monkeypatch):
    outils = service.Outils(
        source=SourceEnMemoire(),
        lecteur=LecteurSimule(),
        vectoriseur=VectoriseurSimule(),
        reclasseur=ReclasseurSimule(),
        qdrant=QdrantClient(":memory:"),
        rapports=RapportsSimules(),
    )
    monkeypatch.setitem(service.app.dependency_overrides, service.creer_outils, lambda: outils)
    return outils


@pytest.mark.parametrize(
    ("attendu", "mise_en_service"), [("livraison@faq-livraison", True), ("absent", False)]
)
def test_une_version_n_est_mise_en_service_que_si_son_evaluation_reussit(
    outils, monkeypatch, tmp_path, attendu, mise_en_service
):
    questions = tmp_path / "questions.toml"
    questions.write_text(
        f'[[questions]]\nquestion = "?"\ndate_commande = 2026-03-01\n'
        f'piege = "aucun"\nattendus = ["{attendu}"]\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(service, "QUESTIONS", questions)

    reponse = TestClient(service.app).post("/ingestions")

    corps = reponse.json()
    version = corps["version"]
    alias = {a.alias_name: a.collection_name for a in outils.qdrant.get_aliases().aliases}
    assert reponse.status_code == 200
    assert re.fullmatch(r"politique_\d{8}_\d{6}", version)
    assert outils.rapports.version == version
    assert alias == ({"politique_courant": version} if mise_en_service else {})
    assert corps["mise_en_service"] is mise_en_service
    assert corps["rapport"] == f"gs://evaluation/rapports/{version}.json"
    assert corps["morceaux"] == 1
    assert corps["ignores"] == ["public/faq/faq-v1.html"]
    assert corps["rejets"] == [{"chemin": "public/faq/casse.html", "raison": "document vide"}]


def test_creer_outils_se_branche_sur_les_buckets_et_le_qdrant_configures(monkeypatch):
    buckets = []
    options_qdrant = {}

    class StockageSimule:
        def __init__(self, project):
            assert project == "projet-test"

        def bucket(self, nom):
            buckets.append(nom)
            return object()

    monkeypatch.setattr(service.storage, "Client", StockageSimule)
    monkeypatch.setattr(service.genai, "Client", lambda **options: object())
    monkeypatch.setattr(service, "QdrantClient", lambda **options: options_qdrant.update(options))
    for nom, valeur in {
        "PROJET_GCP": "projet-test",
        "BUCKET_CORPUS": "corpus-test",
        "BUCKET_EVALUATION": "evaluation-test",
        "QDRANT_URL": "https://qdrant.test",
        "QDRANT_API_KEY": "fausse-cle",
    }.items():
        monkeypatch.setenv(nom, valeur)

    outils = service.creer_outils()

    assert isinstance(outils.source, SourceBucket)
    assert buckets == ["corpus-test", "evaluation-test"]
    assert (options_qdrant["url"], options_qdrant["api_key"]) == (
        "https://qdrant.test",
        "fausse-cle",
    )
