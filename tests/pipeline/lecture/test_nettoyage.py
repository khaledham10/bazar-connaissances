import pytest

from bazar_connaissances.pipeline.lecture.modeles import (
    LectureImpossible,
    NoteBasDePage,
    Texte,
    Titre,
)
from bazar_connaissances.pipeline.lecture.nettoyage import (
    nettoyer_html,
    nettoyer_markdown,
    replacer_notes_de_bas_de_page,
    retirer_marqueur_de_liste,
    retirer_sections_inutiles,
)


def test_retirer_sections_inutiles_enleve_le_sommaire():
    blocs = [
        Titre("Sommaire"),
        Texte("1. Le ton ... 3"),
        Titre("1. Le ton"),
        Texte("Restez courtois."),
    ]

    resultat = list(retirer_sections_inutiles(blocs))

    assert resultat == [Titre("1. Le ton"), Texte("Restez courtois.")]


def test_nettoyer_html_refuse_une_page_sans_main():
    with pytest.raises(LectureImpossible, match="sans balise <main>"):
        nettoyer_html(b"<html><body><p>Bonjour</p></body></html>")


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [
        ("Comptez les tailles. 2.", "Comptez les tailles."),
        ("payé (REM-3) ; ·", "payé (REM-3) ;"),
        ("Le délai passe de 30 à 14.", "Le délai passe de 30 à 14."),
    ],
)
def test_retirer_marqueur_de_liste(texte, attendu):
    assert retirer_marqueur_de_liste(texte) == attendu


def test_retirer_sections_inutiles_reconnait_un_titre_numerote():
    blocs = [Texte("Utile."), Titre("10. Historique des versions"), Texte("1.0, première version")]

    assert list(retirer_sections_inutiles(blocs)) == [Texte("Utile.")]


def test_retirer_sections_inutiles_garde_tout_sans_section_inutile():
    blocs = [Titre("1. Le ton"), Texte("Restez courtois.")]

    assert list(retirer_sections_inutiles(blocs)) == blocs


def test_nettoyer_html_refuse_un_main_vide():
    with pytest.raises(LectureImpossible, match="vide"):
        nettoyer_html(b"<main>  </main>")


def test_nettoyer_html_garde_le_contenu_principal_sans_balises_dans_les_phrases():
    page = b"<nav>Panier</nav><main><p>Sous <strong>2 jours</strong>, voir <a>REM-4</a>.</p></main>"

    assert nettoyer_html(page) == b"<main><p>Sous 2 jours, voir REM-4.</p></main>"


def test_nettoyer_markdown_retire_les_metadonnees_et_la_mise_en_forme():
    page = "# Titre\n**Espace** : Procédures\nEn vigueur\n## Règle\n**Note** : voir `REM-4`.\n"

    resultat = nettoyer_markdown(page.encode()).decode()

    assert resultat == "# Titre\nEn vigueur\n## Règle\nNote : voir REM-4.\n"


def test_replacer_notes_de_bas_de_page_met_la_note_apres_le_texte_qui_l_appelle():
    blocs = [
        Texte("Emballage ouvert ou non 3 .", page=2),
        Titre("5. Frais de retour", page=2),
        NoteBasDePage("3. Sauf article abîmé.", page=2),
    ]

    assert replacer_notes_de_bas_de_page(blocs) == [
        Texte("Emballage ouvert ou non 3 .", page=2),
        Texte("3. Sauf article abîmé.", page=2),
        Titre("5. Frais de retour", page=2),
    ]


@pytest.mark.parametrize(
    ("texte", "page", "note"),
    [
        pytest.param("Les 3 articles ouverts 3 .", 1, "3. Sauf abîmé.", id="deux appels"),
        pytest.param("Aucun appel.", 1, "3. Sauf abîmé.", id="aucun appel"),
        pytest.param("Ouvert ou non 3 .", 2, "3. Sauf abîmé.", id="appel sur une autre page"),
        pytest.param("Ouvert ou non 3 .", 1, "Sauf abîmé.", id="note sans numéro"),
    ],
)
def test_replacer_notes_de_bas_de_page_laisse_la_note_en_bas_dans_le_doute(texte, page, note):
    blocs = [Texte(texte, page), Titre("Fin", page=1), NoteBasDePage(note, page=1)]

    assert replacer_notes_de_bas_de_page(blocs) == [*blocs[:2], Texte(note, page=1)]
