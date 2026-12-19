from datetime import date

from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.ecriture.points import creer_point
from bazar_connaissances.pipeline.metadonnees.modeles import Periode
from bazar_connaissances.pipeline.modeles import MorceauPret

MORCEAU = Morceau("REM-4@cgv-remboursements-v1", "Remboursements › REM-4", "Sous 5 jours.", page=3)


def preparer(periode: Periode) -> MorceauPret:
    return MorceauPret(MORCEAU, "public/cgv/remboursements-v1.html", "publique", 1, periode)


def test_un_point_porte_le_vecteur_le_texte_et_les_metadonnees():
    point = creer_point(preparer(Periode(date(2026, 1, 1), date(2026, 10, 31))), (0.1, -0.2))

    assert point.vector == {"dense": [0.1, -0.2]}
    assert point.payload == {
        "identifiant": "REM-4@cgv-remboursements-v1",
        "contexte": "Remboursements › REM-4",
        "texte": "Remboursements › REM-4\nSous 5 jours.",
        "empreinte": MORCEAU.empreinte,
        "page": 3,
        "chemin": "public/cgv/remboursements-v1.html",
        "visibilite": "publique",
        "priorite": 1,
        "valide_du": "2026-01-01",
        "valide_au": "2026-10-31",
    }


def test_une_periode_sans_fin_donne_une_date_de_fin_vide():
    point = creer_point(preparer(Periode(date(2026, 11, 1))), (0.1,))

    assert point.payload["valide_au"] is None


def test_l_id_est_le_meme_a_chaque_passage():
    point = creer_point(preparer(Periode(date(2026, 1, 1))), (0.1,))

    assert point.id == "d39cd83e-70e6-58d8-81c4-27c78db856a0"
