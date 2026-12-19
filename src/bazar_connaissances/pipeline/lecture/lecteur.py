"""Transforme un fichier brut en DocumentLu, grâce à Docling."""

from collections.abc import Iterator
from io import BytesIO
from pathlib import PurePosixPath

from docling.datamodel.base_models import DocumentStream, InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.exceptions import ConversionError
from docling_core.types.doc import (
    ContentLayer,
    DocItem,
    DocItemLabel,
    DoclingDocument,
    ListItem,
    NodeItem,
    SectionHeaderItem,
    TableItem,
    TextItem,
    TitleItem,
)

from bazar_connaissances.pipeline.lecture.modeles import (
    Bloc,
    DocumentLu,
    FichierSource,
    LectureImpossible,
    LigneTableau,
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

# `bytes` rend le contenu tel quel : un CSV n'a pas de bruit, un PDF se nettoie après lecture.
NETTOYAGES = {".html": nettoyer_html, ".md": nettoyer_markdown, ".csv": bytes, ".pdf": bytes}


class LecteurDocling:
    """Seul endroit du projet qui connaît Docling."""

    def __init__(self) -> None:
        sans_ocr = PdfPipelineOptions(do_ocr=False)
        self._convertisseur = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=sans_ocr)}
        )

    def lire(self, fichier: FichierSource) -> DocumentLu:
        nom = PurePosixPath(fichier.chemin)
        nettoyer = NETTOYAGES.get(nom.suffix)
        if nettoyer is None:
            raise LectureImpossible("format non pris en charge")

        document = self._convertir_avec_docling(nom.name, nettoyer(fichier.contenu))
        blocs = tuple(
            retirer_sections_inutiles(
                replacer_notes_de_bas_de_page(_extraire_blocs(document.body, document))
            )
        )

        if not blocs:
            raise LectureImpossible("document vide")
        if isinstance(blocs[0], Titre):
            return DocumentLu(fichier.chemin, titre=blocs[0].texte, blocs=blocs[1:])
        return DocumentLu(fichier.chemin, titre=_deduire_titre_du_nom(nom), blocs=blocs)

    def _convertir_avec_docling(self, nom: str, contenu: bytes) -> DoclingDocument:
        flux = DocumentStream(name=nom, stream=BytesIO(contenu))
        try:
            return self._convertisseur.convert(flux).document
        except ConversionError as erreur:
            raise LectureImpossible("fichier refusé par Docling") from erreur


def _deduire_titre_du_nom(nom: PurePosixPath) -> str:
    return nom.stem.replace("-", " ").capitalize()


def _extraire_blocs(noeud: NodeItem, document: DoclingDocument) -> Iterator[Bloc | NoteBasDePage]:
    """Parcourt l'arbre de Docling et rend ses blocs dans l'ordre de lecture."""
    for reference in noeud.children:
        element = reference.resolve(document)
        if element.content_layer is ContentLayer.FURNITURE:
            continue
        if isinstance(element, TitleItem | SectionHeaderItem):
            yield Titre(element.text, page=_trouver_page(element))
        elif isinstance(element, ListItem):
            yield Texte(retirer_marqueur_de_liste(element.text), page=_trouver_page(element))
        elif isinstance(element, TextItem) and element.label is DocItemLabel.FOOTNOTE:
            yield NoteBasDePage(element.text, page=_trouver_page(element))
        elif isinstance(element, TextItem):
            yield Texte(element.text, page=_trouver_page(element))
        elif isinstance(element, TableItem):
            yield from _extraire_lignes(element, document)
        yield from _extraire_blocs(element, document)


def _extraire_lignes(tableau: TableItem, document: DoclingDocument) -> Iterator[LigneTableau]:
    for ligne in tableau.export_to_dataframe(doc=document).to_dict("records"):
        cellules = {str(entete): str(valeur) for entete, valeur in ligne.items()}
        yield LigneTableau(cellules, page=_trouver_page(tableau))


def _trouver_page(element: DocItem) -> int | None:
    """Numéro de page, connu seulement pour les PDF."""
    return element.prov[0].page_no if element.prov else None
