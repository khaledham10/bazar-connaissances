from bazar_connaissances.commun.reglages import TAILLE_MAX
from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.decoupage.recoupeur import recouper_si_trop_long


def phrase(lettre: str, taille: int) -> str:
    return lettre * (taille - 1) + "."


def test_un_morceau_a_la_taille_maximale_reste_intact():
    morceau = Morceau(
        "enquete@procedure",
        "Procédure › Enquête",
        f"{phrase('a', 800)}\n{phrase('b', TAILLE_MAX - 801)}",
    )

    assert list(recouper_si_trop_long(morceau)) == [morceau]


def test_un_morceau_trop_long_est_coupe_entre_deux_phrases_en_repetant_la_fin():
    debut, fin, suite = phrase("a", 1400), phrase("b", 100), phrase("c", 500)
    morceau = Morceau("enquete@procedure", "Procédure › Enquête", f"{debut} {fin} {suite}", page=2)

    assert list(recouper_si_trop_long(morceau)) == [
        Morceau("enquete@procedure", "Procédure › Enquête", f"{debut} {fin}", page=2),
        Morceau("enquete@procedure", "Procédure › Enquête", f"{fin} {suite}", page=2),
    ]


def test_une_phrase_plus_longue_que_le_chevauchement_n_est_pas_repetee():
    premiere, seconde = phrase("a", 1000), phrase("b", 1000)

    contenus = [m.contenu for m in recouper_si_trop_long(Morceau("", "", f"{premiere}\n{seconde}"))]

    assert contenus == [premiere, seconde]


def test_une_phrase_plus_longue_que_la_limite_n_est_jamais_coupee():
    morceau = Morceau("enquete@procedure", "Procédure › Enquête", phrase("a", TAILLE_MAX + 1))

    assert list(recouper_si_trop_long(morceau)) == [morceau]


def test_un_debut_court_est_repete_en_entier_devant_une_phrase_enorme():
    debut, suite = phrase("a", 100), phrase("b", TAILLE_MAX)

    contenus = [m.contenu for m in recouper_si_trop_long(Morceau("", "", f"{debut} {suite}"))]

    assert contenus == [debut, f"{debut} {suite}"]
