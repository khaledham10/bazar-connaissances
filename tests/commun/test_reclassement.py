from datetime import date
from types import SimpleNamespace

import pytest
from google.genai import errors

from bazar_connaissances.commun.modeles import Passage
from bazar_connaissances.commun.reclassement import ReclasseurGemini


def passage(identifiant: str) -> Passage:
    return Passage(
        identifiant=identifiant,
        contexte="",
        texte=f"Texte de {identifiant}",
        chemin="",
        page=None,
        visibilite="publique",
        priorite=1,
        valide_du=date(2026, 1, 1),
        valide_au=None,
        score=0.5,
    )


PASSAGES = [passage("A"), passage("B"), passage("C")]


class ModelesSimules:
    """Remplace l'API de Gemini : rend la réponse choisie, ou lève l'erreur choisie."""

    def __init__(self, reponse):
        self._reponse = reponse
        self.appels = []

    def generate_content(self, **appel):
        self.appels.append(appel)
        if isinstance(self._reponse, Exception):
            raise self._reponse
        return SimpleNamespace(text=self._reponse)


def reclasser(reponse, passages=PASSAGES):
    modeles = ModelesSimules(reponse)
    classes = ReclasseurGemini(SimpleNamespace(models=modeles)).reclasser("Quand ?", passages)
    return [classe.identifiant for classe in classes], modeles.appels


def test_les_passages_les_mieux_notes_passent_devant():
    classes, appels = reclasser(
        '[{"passage": 0, "note": 1}, {"passage": 1, "note": 4}, {"passage": 2, "note": 9}]'
    )

    assert classes == ["C", "B", "A"]
    assert appels[0]["contents"] == (
        "Question : Quand ?\n\n[0] Texte de A\n\n[1] Texte de B\n\n[2] Texte de C"
    )


def test_a_note_egale_ou_absente_l_ordre_recu_est_garde():
    classes, _ = reclasser('[{"passage": 2, "note": 5}, {"passage": 7, "note": 10}]')

    assert classes == ["C", "A", "B"]


@pytest.mark.parametrize(
    "reponse",
    [errors.APIError(503, {"error": {"message": "indisponible"}}), None, "pas du JSON"],
    ids=["API en panne", "réponse vide", "réponse illisible"],
)
def test_si_le_llm_echoue_l_ordre_recu_est_garde_et_signale(reponse, caplog):
    classes, _ = reclasser(reponse)

    assert classes == ["A", "B", "C"]
    assert "Reclassement impossible" in caplog.text


def test_sans_passage_le_llm_n_est_pas_appele():
    assert reclasser("[]", passages=[]) == ([], [])
