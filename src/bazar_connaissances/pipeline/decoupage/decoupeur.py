"""Coupe un document en morceaux en suivant sa structure : titres et lignes de tableau."""

from collections.abc import Iterator
from dataclasses import dataclass

from bazar_connaissances.pipeline.decoupage.identifiants import (
    nommer_section,
    numeroter_doublons,
)
from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.decoupage.recoupeur import recouper_si_trop_long
from bazar_connaissances.pipeline.lecture.modeles import (
    DocumentLu,
    LigneTableau,
    Texte,
    Titre,
)


@dataclass(frozen=True)
class Section:
    """Blocs situés entre un titre et le suivant."""

    identifiant: str
    contexte: str
    blocs: tuple[Texte | LigneTableau, ...]


def decouper_en_morceaux(document: DocumentLu) -> tuple[Morceau, ...]:
    morceaux = (
        morceau
        for section in _regrouper_par_section(document)
        for morceau in _convertir_en_morceaux(section)
    )
    return tuple(numeroter_doublons(morceaux))


def _regrouper_par_section(document: DocumentLu) -> Iterator[Section]:
    identifiant = nommer_section(document.titre, document.chemin)
    contexte = document.titre
    blocs: list[Texte | LigneTableau] = []
    for bloc in document.blocs:
        if isinstance(bloc, Titre):
            yield Section(identifiant, contexte, tuple(blocs))
            identifiant = nommer_section(bloc.texte, document.chemin)
            contexte = f"{document.titre} › {bloc.texte}"
            blocs = []
        else:
            blocs.append(bloc)
    yield Section(identifiant, contexte, tuple(blocs))


def _convertir_en_morceaux(section: Section) -> Iterator[Morceau]:
    textes = [bloc for bloc in section.blocs if isinstance(bloc, Texte)]
    lignes = [bloc for bloc in section.blocs if isinstance(bloc, LigneTableau)]
    if textes:
        yield from recouper_si_trop_long(_reunir_textes_en_morceau(section, textes))
    for ligne in lignes:
        yield _convertir_ligne_en_morceau(section, ligne)


def _reunir_textes_en_morceau(section: Section, textes: list[Texte]) -> Morceau:
    contenu = "\n".join(texte.texte for texte in textes)
    return Morceau(section.identifiant, section.contexte, contenu, textes[0].page)


def _convertir_ligne_en_morceau(section: Section, ligne: LigneTableau) -> Morceau:
    contenu = "\n".join(f"{entete} : {valeur}" for entete, valeur in ligne.cellules.items())
    return Morceau(section.identifiant, section.contexte, contenu, ligne.page)
