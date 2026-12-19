import pytest

from bazar_connaissances.pipeline.decoupage.identifiants import nommer_section, numeroter_doublons
from bazar_connaissances.pipeline.decoupage.modeles import Morceau


@pytest.mark.parametrize(
    ("titre", "chemin", "attendu"),
    [
        (
            "REM-4 · Délai d'émission",
            "public/cgv/remboursements-v2.html",
            "REM-4@cgv-remboursements-v2",
        ),
        (
            "2. Quand ouvrir l'enquête ?",
            "interne/procedures/enquete.pdf",
            "quand-ouvrir-l-enquete@procedures-enquete",
        ),
    ],
)
def test_nommer_section_depuis_son_titre_et_son_document(titre, chemin, attendu):
    assert nommer_section(titre, chemin) == attendu


def test_numeroter_doublons_laisse_le_premier_et_numerote_les_suivants():
    morceaux = [Morceau(nom, "Contexte", "Contenu") for nom in ("a@doc", "a@doc", "b@doc", "a@doc")]

    noms = [morceau.identifiant for morceau in numeroter_doublons(morceaux)]

    assert noms == ["a@doc", "a@doc#2", "b@doc", "a@doc#3"]
