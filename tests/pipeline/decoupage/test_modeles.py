from dataclasses import replace

from bazar_connaissances.pipeline.decoupage.modeles import Morceau

MORCEAU = Morceau("REM-4@cgv", "Remboursements › REM-4", "Sous 2 jours ouvrés.", page=1)


def test_le_texte_commence_par_le_contexte():
    assert MORCEAU.texte == "Remboursements › REM-4\nSous 2 jours ouvrés."


def test_l_empreinte_change_avec_le_texte():
    assert replace(MORCEAU, contenu="Sous 5 jours ouvrés.").empreinte != MORCEAU.empreinte
    assert replace(MORCEAU, contexte="Retours › RET-4").empreinte != MORCEAU.empreinte


def test_l_empreinte_ne_depend_que_du_texte():
    assert replace(MORCEAU, page=2).empreinte == MORCEAU.empreinte
