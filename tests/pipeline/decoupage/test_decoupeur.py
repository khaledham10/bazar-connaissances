from bazar_connaissances.pipeline.decoupage.decoupeur import decouper_en_morceaux
from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.lecture.modeles import (
    Bloc,
    DocumentLu,
    LigneTableau,
    Texte,
    Titre,
)


def document(*blocs: Bloc) -> DocumentLu:
    return DocumentLu("public/cgv/remboursements-v2.html", "Remboursements", blocs)


def test_un_titre_ouvre_un_morceau_et_le_suivant_le_ferme():
    morceaux = decouper_en_morceaux(
        document(
            Titre("REM-4"),
            Texte("Sous 2 jours ouvrés."),
            Titre("REM-5"),
            Texte("Selon la banque :"),
            Texte("PayPal : 1 à 3 jours."),
        )
    )

    assert morceaux == (
        Morceau("REM-4@cgv-remboursements-v2", "Remboursements › REM-4", "Sous 2 jours ouvrés."),
        Morceau(
            "REM-5@cgv-remboursements-v2",
            "Remboursements › REM-5",
            "Selon la banque :\nPayPal : 1 à 3 jours.",
        ),
    )


def test_le_texte_avant_le_premier_titre_a_le_document_pour_contexte():
    assert decouper_en_morceaux(document(Texte("En vigueur."))) == (
        Morceau("remboursements@cgv-remboursements-v2", "Remboursements", "En vigueur."),
    )


def test_un_titre_sans_contenu_ne_donne_aucun_morceau():
    assert decouper_en_morceaux(document(Titre("REM-4"))) == ()


def test_chaque_ligne_de_tableau_est_un_morceau_avec_ses_entetes():
    morceaux = decouper_en_morceaux(
        document(
            Titre("Délais"),
            Texte("Avant le tableau.", page=1),
            LigneTableau({"Transporteur": "DPD", "Délai": "11 jours"}, page=2),
            LigneTableau({"Transporteur": "GLS", "Délai": "13 jours"}, page=2),
            Texte("Après le tableau.", page=3),
        )
    )

    contexte = "Remboursements › Délais"
    assert morceaux == (
        Morceau(
            "delais@cgv-remboursements-v2", contexte, "Avant le tableau.\nAprès le tableau.", page=1
        ),
        Morceau(
            "delais@cgv-remboursements-v2#2",
            contexte,
            "Transporteur : DPD\nDélai : 11 jours",
            page=2,
        ),
        Morceau(
            "delais@cgv-remboursements-v2#3",
            contexte,
            "Transporteur : GLS\nDélai : 13 jours",
            page=2,
        ),
    )


def test_une_section_trop_longue_donne_plusieurs_morceaux_de_meme_contexte():
    morceaux = decouper_en_morceaux(
        document(Titre("Enquête"), Texte("a" * 1000), Texte("b" * 1000))
    )

    assert morceaux == (
        Morceau("enquete@cgv-remboursements-v2", "Remboursements › Enquête", "a" * 1000),
        Morceau("enquete@cgv-remboursements-v2#2", "Remboursements › Enquête", "b" * 1000),
    )
