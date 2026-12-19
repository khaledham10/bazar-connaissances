import pytest
from docling_core.types.doc import (
    BoundingBox,
    ContentLayer,
    DocItemLabel,
    DoclingDocument,
    ProvenanceItem,
)

from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.modeles import (
    DocumentLu,
    FichierSource,
    LectureImpossible,
    LigneTableau,
    Texte,
    Titre,
)


@pytest.fixture(scope="module")
def lecteur():
    return LecteurDocling()


def test_lire_une_page_html(lecteur):
    page = "<main><h1>Retours</h1><h2>RET-3</h2><p>Sous 14 jours.</p><ul><li>Photo</li></ul></main>"

    assert lecteur.lire(FichierSource("cgv/retours.html", page.encode())) == DocumentLu(
        chemin="cgv/retours.html",
        titre="Retours",
        blocs=(Titre("RET-3"), Texte("Sous 14 jours."), Texte("Photo")),
    )


def test_lire_un_markdown_sans_sa_table_des_matieres(lecteur):
    page = "# Enquête\n\n## Table des matières\n\n- Objet\n\n## Objet\n\nVoir `LIV-7`.\n"

    document = lecteur.lire(FichierSource("enquete.md", page.encode()))

    assert document.titre == "Enquête"
    assert document.blocs == (Titre("Objet"), Texte("Voir LIV-7."))


def test_lire_un_csv_prend_le_nom_du_fichier_comme_titre(lecteur):
    grille = b"motif;plafond_eur\nretard;2\nperdu;20\n"

    document = lecteur.lire(FichierSource("grilles/gestes-commerciaux.csv", grille))

    assert document.titre == "Gestes commerciaux"
    assert document.blocs == (
        LigneTableau({"motif": "retard", "plafond_eur": "2"}),
        LigneTableau({"motif": "perdu", "plafond_eur": "20"}),
    )


def test_lire_un_pdf_garde_les_pages_et_ignore_le_decor(lecteur, monkeypatch):
    """Docling est remplacé ici : charger ses modèles prendrait trop de temps."""
    page_2 = ProvenanceItem(page_no=2, bbox=BoundingBox(l=0, t=0, r=1, b=1), charspan=(0, 1))
    pdf = DoclingDocument(name="retours")
    pdf.add_text(
        DocItemLabel.PAGE_HEADER, "Bazar Atlas", prov=page_2, content_layer=ContentLayer.FURNITURE
    )
    pdf.add_heading("Retours", prov=page_2)
    pdf.add_text(DocItemLabel.TEXT, "Emballage ouvert ou non 1 .", prov=page_2)
    pdf.add_list_item("Comptez les articles. 2.", prov=page_2, parent=pdf.add_list_group())
    pdf.add_text(DocItemLabel.FOOTNOTE, "1. Sauf article abîmé.", prov=page_2)
    monkeypatch.setattr(lecteur, "_convertir_avec_docling", lambda nom, contenu: pdf)

    assert lecteur.lire(FichierSource("retours.pdf", b"")) == DocumentLu(
        chemin="retours.pdf",
        titre="Retours",
        blocs=(
            Texte("Emballage ouvert ou non 1 .", page=2),
            Texte("1. Sauf article abîmé.", page=2),
            Texte("Comptez les articles.", page=2),
        ),
    )


@pytest.mark.parametrize(
    ("chemin", "contenu", "raison"),
    [
        ("photo.png", b"", "format non pris en charge"),
        ("vide.md", b"", "document vide"),
        ("abime.pdf", b"ceci n'est pas un PDF", "refusé par Docling"),
    ],
)
def test_lire_refuse_un_fichier_illisible(lecteur, chemin, contenu, raison):
    with pytest.raises(LectureImpossible, match=raison):
        lecteur.lire(FichierSource(chemin, contenu))
