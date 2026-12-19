"""Déduit les métadonnées d'un document : visibilité, priorité et période d'effet."""

import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from pathlib import PurePosixPath

from bazar_connaissances.pipeline.lecture.modeles import DocumentLu, LigneTableau, Texte

# Tout est comparé en minuscules et sans accents : voir `_normaliser_texte`.
MOIS = (
    "janvier",
    "fevrier",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "aout",
    "septembre",
    "octobre",
    "novembre",
    "decembre",
)
ANNONCE = (
    r"(?:en vigueur|entree en vigueur|entre en vigueur|applicable|valable|valide"
    r"|date d'effet|prend effet) ?:? ?"
)
DATE = (
    rf"(?:\d{{1,2}}(?:er)? (?:{'|'.join(MOIS)}) \d{{4}}"
    r"|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d\d-\d\d)"
)
# « du … » seul est refusé : sa date de fin a sans doute été oubliée.
PERIODE = re.compile(
    rf"{ANNONCE}(?:"
    rf"du (?P<du>{DATE}) (?:jusqu')?au (?P<au>{DATE})"
    rf"|(?:(?:a compter du|a partir du|depuis le|des le|le) )?(?P<debut>{DATE})"
    rf"(?:,? jusqu'au (?P<fin>{DATE}))?"
    r")\.?"
)


class MetadonneesIncompletes(Exception):
    """Une métadonnée obligatoire manque. Le document est rejeté, les autres continuent."""


@dataclass(frozen=True)
class Origine:
    """Ce que le dossier d'un document dit de lui. Priorité 1 : il prime sur tous les autres."""

    visibilite: str
    priorite: int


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


@dataclass(frozen=True)
class Periode:
    """Jours où un document s'applique, bornes comprises. Sans fin : toujours en vigueur."""

    debut: date
    fin: date | None = None


@dataclass(frozen=True)
class Metadonnees:
    """Tout ce qu'on sait d'un document. Sans période : une grille, datée ligne par ligne."""

    visibilite: str
    priorite: int
    periode: Periode | None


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


def trouver_periode(document: DocumentLu) -> Periode:
    textes = (_normaliser_texte(bloc.texte) for bloc in document.blocs if isinstance(bloc, Texte))
    periodes = {
        _lire_periode(texte)
        for texte in textes
        if PERIODE.fullmatch(texte) or texte.startswith("en vigueur")
    }
    if not periodes:
        raise MetadonneesIncompletes("période d'effet absente")
    if len(periodes) > 1:
        raise MetadonneesIncompletes("plusieurs périodes d'effet")
    return periodes.pop()


def lire_periode_de_ligne(ligne: LigneTableau) -> Periode:
    """Période d'une ligne de grille, lue dans ses colonnes `valide_du` et `valide_au`."""
    debut = _normaliser_texte(ligne.cellules.get("valide_du", ""))
    fin = _normaliser_texte(ligne.cellules.get("valide_au", ""))
    if not debut:
        raise MetadonneesIncompletes("ligne de grille sans date de début")
    return _creer_periode(debut, fin)


def _normaliser_texte(texte: str) -> str:
    """Minuscules, sans accents, espaces simples : « À  compter » → « a compter »."""
    lettres = unicodedata.normalize(
        "NFKD", texte.lower().replace("\N{RIGHT SINGLE QUOTATION MARK}", "'")
    )
    return " ".join("".join(c for c in lettres if not unicodedata.combining(c)).split())


def _lire_periode(phrase: str) -> Periode:
    trouvee = PERIODE.fullmatch(phrase)
    if trouvee is None:
        raise _creer_erreur_de_periode(phrase)
    return _creer_periode(trouvee["du"] or trouvee["debut"], trouvee["au"] or trouvee["fin"])


def _creer_periode(debut: str, fin: str | None) -> Periode:
    try:
        lue = Periode(_lire_date(debut), _lire_date(fin) if fin else None)
    except ValueError as erreur:
        raise _creer_erreur_de_periode(f"{debut} → {fin}") from erreur
    if lue.fin is not None and lue.fin < lue.debut:
        raise _creer_erreur_de_periode(f"{debut} → {fin}")
    return lue


def _creer_erreur_de_periode(texte: str) -> MetadonneesIncompletes:
    return MetadonneesIncompletes(f"période d'effet illisible : {texte}")


def _lire_date(texte: str) -> date:
    """Lit « 1er novembre 2026 », « 01/11/2026 » ou « 2026-11-01 »."""
    if "-" in texte:
        return date.fromisoformat(texte)
    if "/" in texte:
        jour, mois, annee = map(int, texte.split("/"))
        return date(annee, mois, jour)
    jour_ecrit, nom_mois, annee_ecrite = texte.split()
    return date(int(annee_ecrite), MOIS.index(nom_mois) + 1, int(jour_ecrit.removesuffix("er")))
