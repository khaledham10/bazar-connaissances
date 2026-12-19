"""Lit la période d'effet d'un document ou d'une ligne de grille."""

import re
import unicodedata
from datetime import date

from bazar_connaissances.pipeline.lecture.modeles import DocumentLu, LigneTableau, Texte
from bazar_connaissances.pipeline.metadonnees.modeles import MetadonneesIncompletes, Periode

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
