import asyncio
from datetime import date

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError
from starlette.testclient import TestClient

from bazar_connaissances.commun.modeles import Passage
from bazar_connaissances.serveur import application

PASSAGE = Passage(
    identifiant="REM-4@cgv-remboursements-v1",
    contexte="Remboursements",
    texte="Sous 5 jours.",
    chemin="public/cgv/remboursements-v1.html",
    page=None,
    visibilite="publique",
    priorite=1,
    valide_du=date(2026, 1, 1),
    valide_au=date(2026, 10, 31),
    score=0.9,
)


class RechercheSimulee:
    def chercher(self, question, date_commande, k):
        self.demande = (question, date_commande, k)
        return [PASSAGE]


def appeler(recherche, **arguments):
    async def appel():
        async with Client(application.creer_serveur(recherche)) as client:
            return await client.call_tool("chercher_politique", arguments)

    return asyncio.run(appel())


def test_chercher_politique_transmet_la_demande_et_rend_les_passages():
    recherche = RechercheSimulee()

    reponse = appeler(recherche, question="Remboursée quand ?", date_commande="2026-03-01")

    assert recherche.demande == ("Remboursée quand ?", date(2026, 3, 1), 5)
    (passage,) = reponse.structured_content["result"]
    assert passage["identifiant"] == "REM-4@cgv-remboursements-v1"
    assert passage["visibilite"] == "publique"
    assert (passage["valide_du"], passage["valide_au"]) == ("2026-01-01", "2026-10-31")


@pytest.mark.parametrize(
    "arguments",
    [
        {"question": "", "date_commande": "2026-03-01"},
        {"question": "?", "date_commande": "hier"},
        {"question": "?", "date_commande": "2026-03-01", "k": 50},
    ],
    ids=["question vide", "date illisible", "trop de passages"],
)
def test_une_demande_invalide_est_refusee_sans_recherche(arguments):
    recherche = RechercheSimulee()

    with pytest.raises(ToolError):
        appeler(recherche, **arguments)

    assert not hasattr(recherche, "demande")


def test_l_application_cherche_dans_la_version_en_service_et_repond_sur_cloud_run(monkeypatch):
    branchements = []
    monkeypatch.setattr(application.genai, "Client", lambda **options: object())
    monkeypatch.setattr(application, "QdrantClient", lambda **options: options)
    monkeypatch.setattr(
        application, "RecherchePolitique", lambda *outils: branchements.append(outils)
    )
    monkeypatch.setenv("PROJET_GCP", "projet-test")
    monkeypatch.setenv("QDRANT_URL", "https://qdrant.test")
    monkeypatch.setenv("QDRANT_API_KEY", "fausse-cle")

    with TestClient(application.creer_application(), base_url="https://service.run.app") as client:
        reponse = client.post(
            "/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
            headers={"Accept": "application/json, text/event-stream"},
        )

    assert branchements[0][0] == {"url": "https://qdrant.test", "api_key": "fausse-cle"}
    assert branchements[0][3] == "politique_courant"
    assert reponse.status_code == 200
    assert "chercher_politique" in reponse.text
