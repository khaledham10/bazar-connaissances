"""Assemble le découpage et les métadonnées : des morceaux prêts à être vectorisés."""

from dataclasses import dataclass

from bazar_connaissances.pipeline.decoupage.decoupeur import decouper_en_morceaux
from bazar_connaissances.pipeline.decoupage.modeles import Morceau
from bazar_connaissances.pipeline.lecture.lecteur import LecteurDocling
from bazar_connaissances.pipeline.lecture.modeles import (
    DocumentLu,
    LectureImpossible,
    LigneTableau,
    Rejet,
)
from bazar_connaissances.pipeline.lecture.source import SourceCorpus
from bazar_connaissances.pipeline.metadonnees import (
    MetadonneesIncompletes,
    Periode,
    deduire_metadonnees,
    lire_periode_de_ligne,
)


@dataclass(frozen=True)
class MorceauPret:
    """Morceau accompagné de son fichier d'origine et de ce qui permet de le filtrer."""

    morceau: Morceau
    chemin: str
    visibilite: str
    priorite: int
    periode: Periode


@dataclass(frozen=True)
class CorpusPret:
    """Résultat de la préparation : ce qui est prêt, en erreur, et écarté volontairement."""

    morceaux: tuple[MorceauPret, ...]
    rejets: tuple[Rejet, ...]
    ignores: tuple[str, ...]


def preparer_corpus(
    source: SourceCorpus, lecteur: LecteurDocling, perimes: frozenset[str]
) -> CorpusPret:
    """Un fichier en erreur est rejeté avec sa raison, les autres continuent."""
    morceaux: list[MorceauPret] = []
    rejets: list[Rejet] = []
    ignores: list[str] = []
    for fichier in source.lire_fichiers():
        if fichier.chemin in perimes:
            ignores.append(fichier.chemin)
            continue
        try:
            morceaux.extend(preparer_morceaux(lecteur.lire(fichier)))
        except (LectureImpossible, MetadonneesIncompletes) as erreur:
            rejets.append(Rejet(fichier.chemin, raison=str(erreur)))
    return CorpusPret(tuple(morceaux), tuple(rejets), tuple(ignores))


def preparer_morceaux(document: DocumentLu) -> tuple[MorceauPret, ...]:
    metadonnees = deduire_metadonnees(document)
    morceaux = decouper_en_morceaux(document)
    periodes = _trouver_periodes(document, metadonnees.periode, len(morceaux))
    return tuple(
        MorceauPret(morceau, document.chemin, metadonnees.visibilite, metadonnees.priorite, periode)
        for morceau, periode in zip(morceaux, periodes, strict=True)
    )


def _trouver_periodes(
    document: DocumentLu, periode_du_document: Periode | None, nombre_de_morceaux: int
) -> list[Periode]:
    """Celle du document pour tous ; dans une grille, chaque ligne a la sienne."""
    if periode_du_document is not None:
        return [periode_du_document] * nombre_de_morceaux
    return [
        lire_periode_de_ligne(bloc) for bloc in document.blocs if isinstance(bloc, LigneTableau)
    ]
