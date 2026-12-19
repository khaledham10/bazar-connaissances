"""Retire le bruit d'un document, avant Docling (octets) ou après (blocs)."""

import re
from collections.abc import Iterable, Iterator

from bs4 import BeautifulSoup

from bazar_connaissances.pipeline.lecture.modeles import (
    Bloc,
    LectureImpossible,
    NoteBasDePage,
    Texte,
    Titre,
)

# Docling coupe la phrase à chacune de ces balises.
BALISES_DANS_LE_TEXTE = ("a", "strong", "em")

SECTIONS_SANS_CONTENU = {
    "sommaire",
    "table des matières",
    "historique des modifications",
    "historique des versions",
}


def nettoyer_html(contenu: bytes) -> bytes:
    """Garde le contenu principal de la page, avec des phrases d'un seul tenant."""
    principal = BeautifulSoup(contenu, "html.parser").find("main")
    if principal is None:
        raise LectureImpossible("page sans balise <main>")
    if not principal.get_text(strip=True):
        raise LectureImpossible("balise <main> vide")

    for balise in principal.find_all(BALISES_DANS_LE_TEXTE):
        balise.unwrap()
    principal.smooth()
    return principal.encode()


def nettoyer_markdown(contenu: bytes) -> bytes:
    """Retire les métadonnées du wiki, dans l'entête, et la mise en forme des mots."""
    entete, *sections = re.split(r"^(?=## )", contenu.decode(), flags=re.MULTILINE)
    entete = re.sub(r"^\*\*.+?\*\* : .*\n", "", entete, flags=re.MULTILINE)
    return "".join([entete, *sections]).replace("`", "").replace("**", "").encode()


def retirer_sections_inutiles(blocs: Iterable[Bloc]) -> Iterator[Bloc]:
    """Saute les sections qui parlent du document, pas de la politique."""
    garder = True
    for bloc in blocs:
        if isinstance(bloc, Titre):
            nom = re.sub(r"^\d+\.\s*", "", bloc.texte)
            garder = nom.lower() not in SECTIONS_SANS_CONTENU
        if garder:
            yield bloc


def retirer_marqueur_de_liste(element_de_liste: str) -> str:
    """Retire la puce ou le numéro que Docling place à la fin : « …tailles. 2. »."""
    return re.sub(r"(?<=[.;:!?])\s+(\d+\.|·)$", "", element_de_liste)


def replacer_notes_de_bas_de_page(blocs: Iterable[Bloc | NoteBasDePage]) -> list[Bloc]:
    """Met chaque note après le texte qui l'appelle. Dans le doute, elle reste à sa place."""
    ranges: list[Bloc] = []
    for bloc in blocs:
        if isinstance(bloc, NoteBasDePage):
            ranges.insert(_trouver_place_de_la_note(bloc, ranges), Texte(bloc.texte, bloc.page))
        else:
            ranges.append(bloc)
    return ranges


def _trouver_place_de_la_note(note: NoteBasDePage, blocs: list[Bloc]) -> int:
    en_bas = len(blocs)
    numero = re.match(r"\d+", note.texte)
    if numero is None:
        return en_bas

    appel = re.compile(rf" {numero[0]}(?= |$)")
    appels = [
        position
        for position, bloc in enumerate(blocs)
        if isinstance(bloc, Texte) and bloc.page == note.page
        for _ in appel.findall(bloc.texte)
    ]
    return appels[0] + 1 if len(appels) == 1 else en_bas
