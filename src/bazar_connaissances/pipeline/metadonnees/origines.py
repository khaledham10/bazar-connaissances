"""Déduit les métadonnées d'un document : visibilité, priorité et période d'effet."""

from pathlib import PurePosixPath

from bazar_connaissances.pipeline.lecture.modeles import DocumentLu, LigneTableau
from bazar_connaissances.pipeline.metadonnees.modeles import (
    Metadonnees,
    MetadonneesIncompletes,
    Origine,
)
from bazar_connaissances.pipeline.metadonnees.periodes import lire_periode_de_ligne, trouver_periode

DOSSIER_DES_GRILLES = "interne/grilles"
ORIGINES = {
    "public/cgv": Origine("publique", 1),
    "interne/procedures": Origine("interne", 2),
    DOSSIER_DES_GRILLES: Origine("interne", 2),
    "public/faq": Origine("publique", 3),
}


def deduire_origine(chemin: str) -> Origine:
    dossier = _extraire_dossier(chemin)
    if dossier not in ORIGINES:
        raise MetadonneesIncompletes(f"dossier inconnu : {dossier}")
    return ORIGINES[dossier]


def _extraire_dossier(chemin: str) -> str:
    return str(PurePosixPath(chemin).parent)


def deduire_metadonnees(document: DocumentLu) -> Metadonnees:
    source = deduire_origine(document.chemin)
    if _extraire_dossier(document.chemin) == DOSSIER_DES_GRILLES:
        _verifier_dates_des_lignes(document)
        return Metadonnees(source.visibilite, source.priorite, periode=None)
    return Metadonnees(source.visibilite, source.priorite, trouver_periode(document))


def _verifier_dates_des_lignes(grille: DocumentLu) -> None:
    """Une seule ligne mal datée rejette la grille : on n'applique jamais un barème à moitié."""
    for bloc in grille.blocs:
        if not isinstance(bloc, LigneTableau):
            raise MetadonneesIncompletes("texte hors tableau dans une grille")
        lire_periode_de_ligne(bloc)
